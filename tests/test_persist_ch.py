"""CH: flash boundaries, commit protocol, window validation and cut audit."""

import binascii
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from persist_edge_nor_flash_model import NorFlash,PowerLoss
from persist_edge_two_slot_journal import Journal,HEADER,MAX_PAYLOAD
from persist_edge_fault_window_codec import pack_window,unpack_window
from persist_edge_power_cut_capstone import run
from trace_edge_binary_crc_frame import Frame


class FlashTests(unittest.TestCase):
    def test_program_only_one_to_zero_and_erase_restores_ones(self):
        flash=NorFlash()
        flash.program(0,b"\xf0")
        flash.program(0,b"\xe0")
        self.assertEqual(flash.read(0,1),b"\xe0")
        with self.assertRaises(ValueError):
            flash.program(0,b"\xff")
        self.assertEqual(flash.read(0,1),b"\xe0")
        flash.erase_sector(0)
        self.assertEqual(flash.read(0,512),b"\xff"*512)

    def test_page_range_and_bad_transition_are_rejected_before_mutation(self):
        flash=NorFlash()
        for address,data in ((15,b"\x00\x00"),(0,b"\x00"*17),(1024,b"\x00"),(-1,b"x")):
            with self.assertRaises(ValueError):
                flash.program(address,data)
        self.assertEqual(flash.actions,0)
        flash.program(1,b"\x00")
        before=flash.image()
        with self.assertRaises(ValueError):
            flash.program(0,b"\x00\xff")
        self.assertEqual(flash.image(),before)

    def test_torn_program_prefix_and_power_latch_require_reboot(self):
        flash=NorFlash()
        flash.arm_cut(3)
        with self.assertRaises(PowerLoss):
            flash.program(0,b"\x00"*8)
        self.assertEqual(flash.image()[:8],b"\x00"*3+b"\xff"*5)
        with self.assertRaises(PowerLoss):
            flash.read(0,1)
        with self.assertRaises(PowerLoss):
            flash.arm_cut(100)
        self.assertEqual(NorFlash(flash.image()).read(0,8),flash.image()[:8])

    def test_torn_erase_touches_only_prefix_of_target_sector(self):
        flash=NorFlash(bytes(1024))
        flash.arm_cut(5)
        with self.assertRaises(PowerLoss):
            flash.erase_sector(1)
        image=flash.image()
        self.assertEqual(image[:512],bytes(512))
        self.assertEqual(image[512:520],b"\xff"*5+bytes(3))

    def test_invalid_image_budget_and_sector(self):
        with self.assertRaises(ValueError):
            NorFlash(b"short")
        for budget in (-1,1.5,True):
            with self.assertRaises(ValueError):
                NorFlash().arm_cut(budget)
        with self.assertRaises(ValueError):
            NorFlash().erase_sector(2)


def committed_image(records):
    """Independent image fixture: slot, generation, payload; used for wrap cases."""
    image=bytearray(b"\xff"*1024)
    for slot,generation,payload in records:
        header=struct.pack("<4sBIH",b"CHLG",1,generation,len(payload))
        body=header+payload+struct.pack("<I",binascii.crc32(header+payload))
        base=slot*512
        image[base:base+len(body)]=body
        image[base+511]=0
    return bytes(image)


class JournalTests(unittest.TestCase):
    def test_blank_alternating_slots_and_latest_recovery_after_reboot(self):
        flash=NorFlash()
        journal=Journal(flash)
        self.assertIsNone(journal.recover())
        for k in range(4):
            record=journal.append(bytes([k])*10)
            self.assertEqual((record.slot,record.generation),(k%2,k))
            self.assertEqual(Journal(NorFlash(flash.image())).recover(),record)

    def test_marker_is_last_action_and_uses_dedicated_program_page(self):
        flash=NorFlash()
        journal=Journal(flash)
        old=journal.append(b"old")
        payload=b"new"
        before_marker=512+HEADER.size+len(payload)+4
        flash.arm_cut(before_marker)
        with self.assertRaises(PowerLoss):
            journal.append(payload)
        reboot=NorFlash(flash.image())
        self.assertEqual(reboot.read(512+511,1),b"\xff")
        self.assertEqual(Journal(reboot).recover(),old)
        full=NorFlash()
        Journal(full).append(b"x"*MAX_PAYLOAD)
        self.assertEqual(MAX_PAYLOAD,481)
        self.assertEqual(full.read(496,15),b"\xff"*15)
        self.assertEqual(full.read(511,1),b"\x00")

    def test_crc_corruption_of_newest_falls_back_to_previous_slot(self):
        flash=NorFlash()
        journal=Journal(flash)
        old=journal.append(b"previous")
        new=journal.append(b"latest")
        image=bytearray(flash.image())
        image[new.slot*512+HEADER.size]^=1
        self.assertEqual(Journal(NorFlash(image)).recover(),old)

    def test_invalid_marker_or_schema_not_accepted_even_with_crc_valid(self):
        image=bytearray(committed_image(((0,0,b"payload"),)))
        image[511]=0x7f
        self.assertIsNone(Journal(NorFlash(image)).recover())
        image=bytearray(committed_image(((0,0,b"payload"),)))
        image[4]=2
        end=HEADER.size+7
        image[end:end+4]=struct.pack("<I",binascii.crc32(image[:end]))
        self.assertIsNone(Journal(NorFlash(image)).recover())

    def test_generation_wrap_selects_zero_after_maximum(self):
        flash=NorFlash(committed_image(((0,0xffffffff,b"old"),(1,0,b"new"))))
        self.assertEqual(Journal(flash).recover().payload,b"new")
        record=Journal(flash).append(b"next")
        self.assertEqual((record.generation,record.slot),(1,0))

    def test_equal_or_half_range_generations_fail_closed(self):
        for generation in (7,(7+(1<<31))&0xffffffff):
            image=committed_image(((0,7,b"left"),(1,generation,b"right")))
            with self.assertRaises(ValueError):
                Journal(NorFlash(image)).recover()

    def test_oversized_payload_rejected_without_erasing_existing_snapshot(self):
        flash=NorFlash()
        journal=Journal(flash)
        journal.append(b"valid")
        before=flash.image()
        with self.assertRaises(ValueError):
            journal.append(bytes(MAX_PAYLOAD+1))
        self.assertEqual(flash.image(),before)


class CodecTests(unittest.TestCase):
    def test_seventeen_frames_roundtrip_and_capacity(self):
        frames=tuple(Frame(k,k*100,0,0) for k in range(17))
        payload=pack_window(frames)
        self.assertEqual(len(payload),308)
        self.assertEqual(unpack_window(payload),frames)
        full=tuple(Frame(k,k*100,0,0) for k in range(26))
        self.assertLessEqual(len(pack_window(full)),MAX_PAYLOAD)

    def test_count_length_empty_and_oversized_window_rejected(self):
        for payload in (b"",b"\x00\x00",b"\x01\x00",b"\x1b\x00"+bytes(27*18)):
            with self.assertRaises(ValueError):
                unpack_window(payload)
        for frames in ((),tuple(Frame(k,k*100,0,0) for k in range(27))):
            with self.assertRaises(ValueError):
                pack_window(frames)

    def test_inner_crc_and_duplicate_timestamps_rejected(self):
        frame=Frame(0,0,0,0)
        damaged=bytearray(pack_window((frame,)))
        damaged[12]^=1
        with self.assertRaises(ValueError):
            unpack_window(damaged)
        with self.assertRaises(ValueError):
            pack_window((frame,frame))
        with self.assertRaises(ValueError):
            pack_window((frame,Frame(1,101,0,0)))

    def test_valid_sequence_gaps_and_dual_wrap_preserved(self):
        frames=(Frame(65535,0xfffffff0,0,0),Frame(1,184,0,0,1))
        self.assertEqual(unpack_window(pack_window(frames)),frames)


class IntegrationTests(unittest.TestCase):
    def test_every_erase_program_commit_cut_budget_recovers_complete_old_or_new(self):
        result=run()
        self.assertEqual((result.cuts,result.byte_actions),(837,836))
        self.assertEqual((result.old_recovered,result.new_recovered),(836,1))
        self.assertEqual(result.cuts,result.old_recovered+result.new_recovered)
        self.assertEqual((result.payload_bytes,result.window_records),(308,17))


if __name__=="__main__":
    unittest.main()
