"""EE MENTORSHIP - BAI 286 - CE.1: UINT32 MICROSECOND TIMER WRAP.

BUOC 1 - HOP CONG CU
  Counter uint32 co modulus M=2^32, tick 1 us, wrap sau ~71.58 minutes.
    elapsed(now,then)=(now-then) modulo M
  Chi hieu la forward duration khi delta<2^31 (~35.79 minutes).
  exactly half-range khong co ordering duy nhat. reached(now,target)
  dung modular delta de so deadline, ke ca target dang o tuong lai.
  add_us(timestamp,span) chi cho span trong [0,2^31).

BUOC 2 - BAI TOAN TU LAM
  Tu tinh elapsed(0x20,0xfffffff0)=48 us; so voi subtract signed Python.
  Tai sao khong the phan biet clock quay lui voi nhieu vong wrap bi bo lo?

BUOC 3 - PHONG VE
  Tat ca timestamps integer uint32, khong bool/float. Caller PHAI bao dam
  elapsed thuc va khoang cach deadline <half range, gap qua dai khong the
  detect day du chi tu counter. Day la clock arithmetic, khong clock sync
  hay jitter compensation. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test wrap, deadline future/past, half-range va invalid words; commit CE.1.
  Nguon serial-number concept (khong phai timer API): https://www.rfc-editor.org/rfc/rfc1982.html
"""

MASK=(1<<32)-1
HALF=1<<31


def uint32(value):
    if type(value) is not int or not 0<=value<=MASK:
        raise ValueError("Need uint32 timestamp")
    return value


def add_us(timestamp,span):
    uint32(timestamp)
    if type(span) is not int or not 0<=span<HALF:
        raise ValueError("Span must be integer in [0,2^31)")
    return (timestamp+span)&MASK


def elapsed(now,then):
    delta=(uint32(now)-uint32(then))&MASK
    if delta>=HALF:
        raise ValueError("Clock reversed or outside half-range contract")
    return delta


def reached(now,target):
    delta=(uint32(now)-uint32(target))&MASK
    if delta==HALF:
        raise ValueError("Half-range ordering is ambiguous")
    return delta<HALF


if __name__=="__main__":
    print(f"CE.1: elapsed across wrap={elapsed(0x20,0xfffffff0)} us")
