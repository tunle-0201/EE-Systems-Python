"""CF: independent CRC oracle, fragmented transport and forensic timing."""

import binascii
import dataclasses
from pathlib import Path
import random
import struct
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from trace_edge_binary_crc_frame import Frame,SIZE,crc16,decode
from trace_edge_bounded_stream_decoder import StreamDecoder
from trace_edge_sequence_timeline import Timeline
from trace_edge_servo_telemetry_capstone import capture,transport,analyze
from runtime_edge_deadline_servo_capstone import run as servo_run


class FrameTests(unittest.TestCase):
    def test_known_crc_vector_and_independent_stdlib_oracle(self):
        self.assertEqual(crc16(b"123456789"),0x29b1)
        self.assertEqual(crc16(b""),0xffff)
        rng=random.Random(290)
        for size in (1,2,16,64,255):
            data=bytes(rng.randrange(256) for _ in range(size))
            self.assertEqual(crc16(data),binascii.crc_hqx(data,0xffff))

    def test_wire_offsets_byte_order_size_and_roundtrip(self):
        frame=Frame(0x1234,0x12345678,-123,3000,1)
        wire=frame.encode()
        self.assertEqual(SIZE,18)
        self.assertEqual(wire[:10],b"CF\x01\x01\x34\x12\x78\x56\x34\x12")
        self.assertEqual(wire[10:12],(-123).to_bytes(2,"little",signed=True))
        self.assertEqual(wire[12:16],(3000).to_bytes(4,"little",signed=True))
        self.assertEqual(int.from_bytes(wire[16:],"little"),binascii.crc_hqx(wire[:16],0xffff))
        self.assertEqual(decode(wire),frame)

    def test_every_single_bit_corruption_in_frame_is_detected(self):
        wire=Frame(10,20000,-100,3000).encode()
        for bit in range(SIZE*8):
            altered=bytearray(wire)
            altered[bit//8]^=1<<(bit%8)
            with self.assertRaises(ValueError):
                decode(altered)

    def test_crc_valid_unknown_version_reserved_flags_and_magic_are_rejected(self):
        wire=Frame(0,0,0,0).encode()
        for offset,value in ((0,0),(2,2),(3,2)):
            altered=bytearray(wire)
            altered[offset]=value
            altered[-2:]=struct.pack("<H",binascii.crc_hqx(altered[:-2],0xffff))
            with self.assertRaises(ValueError):
                decode(altered)

    def test_field_bounds_and_wrong_length(self):
        valid=Frame(65535,0xffffffff,-32768,-2**31,1)
        self.assertEqual(decode(valid.encode()),valid)
        for kwargs in ({"sequence":65536},{"timestamp_us":-1},{"command_code":32768},
                       {"velocity_um_s":2**31},{"flags":128},{"sequence":True}):
            with self.assertRaises((ValueError,OverflowError)):
                dataclasses.replace(valid,**kwargs)
        for data in (b"",valid.encode()[:-1],valid.encode()+b"x"):
            with self.assertRaises(ValueError):
                decode(data)


class DecoderTests(unittest.TestCase):
    def test_every_two_chunk_split_recovers_identical_frames(self):
        frames=[Frame(k,k*100,-100,3000) for k in range(3)]
        wire=b"".join(frame.encode() for frame in frames)
        for split in range(len(wire)+1):
            decoder=StreamDecoder()
            result=decoder.feed(wire[:split])+decoder.feed(wire[split:])
            self.assertEqual(result,frames)
            self.assertFalse(decoder.buffer)
            self.assertLessEqual(decoder.peak_buffered,SIZE)

    def test_corruption_deleted_byte_and_garbage_resynchronize(self):
        first=Frame(0,0,0,0).encode()
        second=Frame(1,100,1,1).encode()
        third=Frame(2,200,2,2)
        decoder=StreamDecoder()
        result=decoder.feed(b"noise"+first[:5]+first[6:]+second+third.encode())
        self.assertEqual(result,[decode(second),third])
        self.assertGreaterEqual(decoder.rejected_candidates,1)
        self.assertLessEqual(decoder.peak_buffered,SIZE)

    def test_embedded_magic_inside_valid_payload_does_not_split_frame(self):
        frame=Frame(0x4643,100,0x4643,0x4643)
        self.assertGreater(frame.encode().count(b"CF"),1)
        decoder=StreamDecoder()
        self.assertEqual(decoder.feed(frame.encode()),[frame])
        self.assertEqual(decoder.rejected_candidates,0)

    def test_long_garbage_keeps_bounded_internal_memory(self):
        decoder=StreamDecoder()
        self.assertEqual(decoder.feed(b"x"*20000),[])
        self.assertLessEqual(len(decoder.buffer),1)
        self.assertLessEqual(decoder.peak_buffered,SIZE)
        frame=Frame(0,0,0,0)
        self.assertEqual(decoder.feed(frame.encode()),[frame])

    def test_partial_frame_retained_without_padding_and_bad_input_atomic(self):
        frame=Frame(0,0,0,0)
        decoder=StreamDecoder()
        self.assertEqual(decoder.feed(frame.encode()[:7]),[])
        self.assertEqual(len(decoder.buffer),7)
        before=bytes(decoder.buffer)
        with self.assertRaises(ValueError):
            decoder.feed("not bytes")
        self.assertEqual(bytes(decoder.buffer),before)
        self.assertEqual(decoder.feed(frame.encode()[7:]),[frame])


class TimelineTests(unittest.TestCase):
    def test_sequence_and_timestamp_wrap_with_gap(self):
        timeline=Timeline()
        self.assertTrue(timeline.accept(Frame(65535,0xfffffff0,0,0)))
        self.assertTrue(timeline.accept(Frame(1,184,0,0)))
        self.assertEqual((timeline.accepted,timeline.missing,timeline.time_us),(2,1,200))

    def test_duplicate_old_and_ambiguous_sequence_do_not_advance_baseline(self):
        timeline=Timeline()
        first=Frame(100,1000,0,0)
        timeline.accept(first)
        self.assertFalse(timeline.accept(first))
        self.assertFalse(timeline.accept(Frame(99,900,0,0)))
        self.assertFalse(timeline.accept(Frame((100+32768)&0xffff,1100,0,0)))
        self.assertEqual((timeline.duplicates,timeline.out_of_order),(1,2))
        self.assertEqual(timeline.last,first)
        self.assertTrue(timeline.accept(Frame(101,1100,0,0)))

    def test_crc_valid_wrong_timestamp_does_not_hide_missing_frame(self):
        timeline=Timeline()
        timeline.accept(Frame(0,0,0,0))
        wrong=decode(Frame(1,101,0,0).encode())
        self.assertFalse(timeline.accept(wrong))
        self.assertEqual(timeline.timing_errors,1)
        self.assertTrue(timeline.accept(Frame(2,200,0,0)))
        self.assertEqual((timeline.accepted,timeline.missing),(2,1))

    def test_reversed_timestamp_rejected_without_baseline_change(self):
        timeline=Timeline()
        initial=Frame(0,1000,0,0)
        timeline.accept(initial)
        self.assertFalse(timeline.accept(Frame(1,900,0,0)))
        self.assertEqual(timeline.last,initial)
        self.assertEqual(timeline.timing_errors,1)

    def test_first_observed_expiry_and_nonzero_command_diagnostic_latch(self):
        timeline=Timeline()
        timeline.accept(Frame(0,1000,100,3000))
        timeline.accept(Frame(2,1200,0,3000,1))
        self.assertEqual(timeline.first_expiry_us,200)
        timeline.accept(Frame(3,1300,100,3000,0))
        self.assertEqual(timeline.nonzero_after_expiry,1)


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source,cls.frames=capture()

    def test_observer_capture_does_not_change_servo_result(self):
        self.assertEqual(self.source,servo_run(stall=True,start=0xffff0000))
        self.assertEqual(len(self.frames),3000)
        self.assertEqual(len(transport(self.frames)),54000)
        self.assertEqual(self.frames[16].sequence,0)  # sequence wraps independently
        self.assertLess(self.frames[656].timestamp_us,self.frames[655].timestamp_us)

    def test_clean_stream_records_actual_expiry_and_zero_command(self):
        result=analyze(transport(self.frames))
        self.assertEqual((result.accepted,result.missing,result.duplicates),(3000,0,0))
        self.assertEqual(result.first_observed_expiry_us,self.source.expiry_us)
        self.assertEqual(result.nonzero_after_expiry,0)
        # Snapshot timestamp is before plant integration, at the exact lease expiry.
        fault=self.frames[1022]
        self.assertEqual((fault.flags,fault.command_code),(1,0))
        self.assertGreater(fault.velocity_um_s,0)  # zero command has not stopped physical plant

    def test_damaged_stream_distinguishes_actual_and_observed_fault_time(self):
        result=analyze(transport(self.frames,True))
        self.assertEqual((result.accepted,result.missing,result.duplicates),(2995,5,1))
        self.assertEqual(result.rejected_candidates,2)
        self.assertEqual(result.first_observed_expiry_us-self.source.expiry_us,100)
        self.assertEqual(result.nonzero_after_expiry,0)
        self.assertEqual(result.peak_buffered,18)

    def test_truncated_transport_rejected_at_end_of_capture(self):
        with self.assertRaises(ValueError):
            analyze(transport(self.frames)[:-1])
        with self.assertRaises(ValueError):
            servo_run(observer=1)


if __name__=="__main__":
    unittest.main()
