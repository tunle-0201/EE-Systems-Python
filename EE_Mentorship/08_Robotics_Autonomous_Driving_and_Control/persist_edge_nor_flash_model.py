"""EE MENTORSHIP - BAI 298 - CH.1: NOR FLASH & TORN-WRITE FAULT MODEL.

BUOC 1 - HOP CONG CU
  Teaching geometry: 1024 bytes, 2 erase sectors x512, program page 16.
  Erased byte=0xff. Program chi 1->0: (old & requested)==requested.
  program(address,data) toi da 16 bytes, khong cross page. erase_sector()
  set sector ve 0xff. Validate operation TRUOC mutate de reject bad call.
  arm_cut(N): cho phep N byte actions (erase HOAC program), roi mat nguon
  TRUOC action ke tiep. PowerLoss latch; reboot bang NorFlash(old.image()).
  image() la debugger snapshot media, khong phai read khi flash tat nguon.

BUOC 2 - BAI TOAN TU LAM
  Program 0xf0 roi 0xe0 duoc khong? Doi lai 0xff? Cat nguon sau 3 byte
  program va so image truoc/sau reboot. Erase khac program nhu the nao?

BUOC 3 - PHONG VE
  BYTE-ATOMIC prefix fault model la gia dinh minh hoa, KHONG physics NOR.
  Real interrupted program/erase co the lam ca location untrustworthy;
  phai theo datasheet recovery, ECC, page restrictions va voltage rules.
  Chua endurance, WIP/WEL, retention, timing, wear leveling hay MCU driver.
  Geometry nho de exhaustive tests; khong gan voi chip that. RAM 1024 bytes.

BUOC 4 - KIEM CHUNG VA GIT
  Test 1->0, page boundary, torn program/erase, power latch; commit CH.1.
  Sources: https://community.infineon.com/t5/Knowledge-Base-Articles/NOR-Flash-FAQs/ta-p/255345
  https://community.infineon.com/t5/Knowledge-Base-Articles/Recover-Flash-Devices-when-Power-Failure-or-Reset-Happens-During-a-Program-or/ta-p/248567
"""

class PowerLoss(RuntimeError):
    pass


class NorFlash:
    SIZE=1024
    SECTOR=512
    PAGE=16

    def __init__(self,image=None):
        if image is not None and (not isinstance(image,(bytes,bytearray)) or len(image)!=self.SIZE):
            raise ValueError("Image must contain exactly 1024 bytes")
        self.memory=bytearray(b"\xff"*self.SIZE if image is None else image)
        self.powered=True
        self.remaining=None
        self.actions=0

    def image(self):
        return bytes(self.memory)

    def arm_cut(self,after):
        self._power()
        if type(after) is not int or after<0:
            raise ValueError("Cut budget must be a nonnegative integer")
        self.remaining=after

    def _power(self):
        if not self.powered:
            raise PowerLoss("Flash is powered off; construct a rebooted device")

    def _before_byte(self):
        self._power()
        if self.remaining==0:
            self.powered=False
            raise PowerLoss("Injected power loss before next byte action")
        if self.remaining is not None:
            self.remaining-=1
        self.actions+=1

    def _range(self,address,size):
        if type(address) is not int or type(size) is not int or size<0 or not 0<=address<=self.SIZE-size:
            raise ValueError("Flash range out of bounds")

    def read(self,address,size):
        self._power()
        self._range(address,size)
        return bytes(self.memory[address:address+size])

    def program(self,address,data):
        self._power()
        if not isinstance(data,(bytes,bytearray)) or not 1<=len(data)<=self.PAGE:
            raise ValueError("Program needs 1..16 bytes")
        self._range(address,len(data))
        if address//self.PAGE!=(address+len(data)-1)//self.PAGE:
            raise ValueError("Page program cannot cross page boundary")
        if any((self.memory[address+i]&value)!=value for i,value in enumerate(data)):
            raise ValueError("Program cannot change zero bits to one")
        for i,value in enumerate(data):
            self._before_byte()
            self.memory[address+i]&=value

    def erase_sector(self,sector):
        self._power()
        if type(sector) is not int or sector not in (0,1):
            raise ValueError("Sector must be 0 or 1")
        for address in range(sector*self.SECTOR,(sector+1)*self.SECTOR):
            self._before_byte()
            self.memory[address]=0xff


if __name__=="__main__":
    flash=NorFlash()
    flash.arm_cut(3)
    try:
        flash.program(0,b"\x00"*8)
    except PowerLoss:
        print(f"CH.1: rebooted prefix={NorFlash(flash.image()).read(0,8).hex()}")
