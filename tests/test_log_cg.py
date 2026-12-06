"""CG: queue ownership, line-bit budgets, bounded recorder and overload."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from trace_edge_binary_crc_frame import Frame,SIZE
from log_edge_bounded_record_queue import BoundedRecordQueue
from log_edge_uart_bit_budget import UART8N1
from log_edge_fault_window_recorder import FaultWindow
from log_edge_uart_backpressure_capstone import run
from runtime_edge_deadline_servo_capstone import run as servo_run


class QueueTests(unittest.TestCase):
    def test_fifo_and_drop_new_preserves_older_records(self):
        queue=BoundedRecordQueue(2)
        records=[Frame(k,k*100,0,0).encode() for k in range(3)]
        self.assertTrue(queue.push(records[0]))
        self.assertTrue(queue.push(records[1]))
        self.assertFalse(queue.push(records[2]))
        self.assertEqual([queue.pop(),queue.pop(),queue.pop()],[*records[:2],None])
        self.assertEqual((queue.attempted,queue.accepted,queue.dropped,queue.high_water),(3,2,1,2))

    def test_mutable_input_is_copied_before_enqueue(self):
        queue=BoundedRecordQueue()
        record=bytearray(Frame(0,0,0,0).encode())
        original=bytes(record)
        queue.push(record)
        record[0]^=1
        self.assertEqual(queue.pop(),original)

    def test_repeated_overload_never_exceeds_capacity(self):
        queue=BoundedRecordQueue(3)
        for k in range(1000):
            queue.push(bytes(SIZE))
            if k%7==0:
                queue.pop()
            self.assertLessEqual(len(queue),3)
        self.assertEqual(queue.attempted,queue.accepted+queue.dropped)
        self.assertGreater(queue.dropped,0)

    def test_invalid_record_does_not_change_accounting(self):
        queue=BoundedRecordQueue()
        for record in (b"",bytes(SIZE-1),"x"*SIZE):
            with self.assertRaises(ValueError):
                queue.push(record)
        self.assertEqual(queue.attempted,0)
        for capacity in (0,4097,1.5,True):
            with self.assertRaises(ValueError):
                BoundedRecordQueue(capacity)


class UARTTests(unittest.TestCase):
    def make_queue(self,count=2):
        queue=BoundedRecordQueue(max(count,1))
        frames=[Frame(k,k*100,k,100).encode() for k in range(count)]
        for frame in frames:
            queue.push(frame)
        return queue,b"".join(frames)

    def test_first_byte_requires_all_ten_line_bits(self):
        queue,wire=self.make_queue()
        link=UART8N1(115200)
        self.assertEqual(link.advance(86,queue),b"")
        self.assertEqual(link.advance(1,queue),wire[:1])
        self.assertEqual(link.completed_bytes,1)

    def test_sub_bit_interval_reserves_active_frame_without_emitting_byte(self):
        queue,_=self.make_queue(1)
        link=UART8N1(1200)
        self.assertEqual(link.advance(100,queue),b"")
        self.assertTrue(link.busy)
        self.assertEqual(len(queue),0)
        self.assertEqual(link.fraction,120000)

    def test_frame_boundary_is_180_bits_at_one_megabaud(self):
        queue,wire=self.make_queue(1)
        link=UART8N1(1_000_000)
        first=link.advance(179,queue)
        self.assertEqual(len(first),17)
        self.assertTrue(link.busy)
        self.assertEqual(first+link.advance(1,queue),wire)
        self.assertFalse(link.busy)

    def test_fractional_bit_accumulation_preserves_throughput(self):
        queue,wire=self.make_queue(10)
        link=UART8N1(115200)
        output=b"".join(link.advance(1,queue) for _ in range(1000))
        self.assertEqual(len(output),(115200*1000)//10_000_000)
        self.assertEqual(output,wire[:11])

    def test_busy_chunking_matches_one_interval_exactly(self):
        queue_a,wire=self.make_queue(10)
        queue_b,_=self.make_queue(10)
        a,b=UART8N1(115200),UART8N1(115200)
        whole=a.advance(1000,queue_a)
        split=b"".join(b.advance(100,queue_b) for _ in range(10))
        self.assertEqual(whole,split)
        self.assertEqual(whole,wire[:11])
        self.assertEqual((a.index,a.bits_in_byte,a.fraction),(b.index,b.bits_in_byte,b.fraction))

    def test_idle_time_cannot_be_banked_for_future_payload(self):
        queue,_=self.make_queue(0)
        link=UART8N1(115200)
        self.assertEqual(link.advance(1_000_000,queue),b"")
        queue.push(Frame(0,0,0,0).encode())
        self.assertEqual(link.advance(86,queue),b"")
        self.assertEqual(len(link.advance(1,queue)),1)

    def test_invalid_interval_is_atomic_and_invalid_baud_rejected(self):
        queue,_=self.make_queue()
        link=UART8N1(115200)
        before=vars(link).copy()
        for duration in (0,-1,1.5,1_000_001):
            with self.assertRaises(ValueError):
                link.advance(duration,queue)
            self.assertEqual(vars(link),before)
            self.assertEqual(len(queue),2)
        for baud in (0,1199,10_000_001,115200.0):
            with self.assertRaises(ValueError):
                UART8N1(baud)


class RecorderTests(unittest.TestCase):
    def test_retains_last_pre_records_and_exact_post_count_then_freezes(self):
        recorder=FaultWindow(2,2)
        for k in range(10):
            recorder.observe(Frame(k,k*100,0,0,int(k>=5)))
        self.assertTrue(recorder.complete)
        self.assertEqual([frame.sequence for frame in recorder.records],[3,4,5,6,7])
        self.assertEqual(len(recorder.history),0)

    def test_trigger_before_history_full(self):
        recorder=FaultWindow(8,1)
        recorder.observe(Frame(0,0,0,0))
        recorder.observe(Frame(1,100,0,0,1))
        self.assertFalse(recorder.complete)
        recorder.observe(Frame(2,200,0,0,1))
        self.assertTrue(recorder.complete)
        self.assertEqual(len(recorder.records),3)

    def test_zero_pre_and_post_freezes_trigger_only(self):
        recorder=FaultWindow(0,0)
        recorder.observe(Frame(0,0,0,0))
        fault=Frame(1,100,0,0,1)
        recorder.observe(fault)
        recorder.observe(Frame(2,200,0,0,1))
        self.assertEqual(recorder.records,[fault])
        self.assertTrue(recorder.complete)

    def test_without_fault_only_pre_history_is_retained(self):
        recorder=FaultWindow(8,8)
        for k in range(1000):
            recorder.observe(Frame(k,k*100,0,0))
        self.assertEqual(len(recorder.history),8)
        self.assertEqual(recorder.records,[])
        self.assertFalse(recorder.triggered)

    def test_invalid_window_and_invalid_frame_rejected(self):
        for pre,post in ((-1,8),(8,1025),(1.5,8)):
            with self.assertRaises(ValueError):
                FaultWindow(pre,post)
        recorder=FaultWindow()
        with self.assertRaises(ValueError):
            recorder.observe(b"not validated")
        self.assertEqual(len(recorder.history),0)


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.slow_source,cls.slow=run(115200)
        cls.fast_source,cls.fast=run(2000000)

    def test_logger_baud_does_not_change_servo_result(self):
        self.assertEqual(self.slow_source,self.fast_source)
        self.assertEqual(self.fast_source,servo_run(stall=True,start=0xffff0000))

    def test_fast_link_has_capacity_for_full_offered_load(self):
        self.assertEqual((self.fast.produced,self.fast.received,self.fast.dropped),(3000,3000,0))
        self.assertEqual(self.fast.observed_missing,0)
        self.assertEqual(self.fast.queue_high_water,1)
        self.assertEqual(self.fast.drain_us,0)

    def test_slow_link_drops_records_and_tail_loss_requires_producer_counter(self):
        self.assertEqual((self.slow.received,self.slow.dropped),(208,2792))
        self.assertEqual(self.slow.produced,self.slow.received+self.slow.dropped)
        self.assertEqual(self.slow.queue_high_water,16)
        self.assertLess(self.slow.observed_missing,self.slow.dropped)
        self.assertGreater(self.slow.drain_us,0)

    def test_capture_timestamp_and_arrival_timestamp_are_distinct(self):
        self.assertEqual(self.fast.first_expiry_acquired_us,102200)
        self.assertEqual(self.fast.first_expiry_arrived_us,102300)
        self.assertGreater(self.slow.first_expiry_acquired_us,self.slow_source.expiry_us)
        self.assertGreater(self.slow.first_expiry_arrived_us,self.slow.first_expiry_acquired_us)
        self.assertGreater(self.slow.first_expiry_arrived_us,self.fast.first_expiry_arrived_us)

    def test_fixed_record_count_window_does_not_imply_fixed_time_span(self):
        self.assertEqual((self.slow.frozen_records,self.fast.frozen_records),(17,17))
        self.assertEqual(self.fast.window_span_us,1600)
        self.assertGreater(self.slow.window_span_us,self.fast.window_span_us)
        self.assertEqual(self.slow.window_span_us,25000)


if __name__=="__main__":
    unittest.main()
