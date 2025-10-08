import serial
import time

ser = serial.Serial(   
    port='/dev/tty.usbserial-1120',
    baudrate = 9600,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS,
    timeout=1)

def hxRead(bSize):
    rData = bytearray()
    count = 0

    # Wait for start byte 0xB0
    lastByte = ser.read(1)
    while lastByte != b'\xb0':
        if lastByte == b'':
            return bytearray()  # or None
        lastByte = ser.read(1)
    rData.append(lastByte[0])
    count = 1
    # Now read data bytes
    while count < bSize:
      lastByte = ser.read(1)
      if lastByte == b'':
        break
      rData.append(lastByte[0])
      count += 1

#   print(f"Read {count} byte(s): {rData.hex()}")
    return rData

def calc_checksum(data_bytes):
    """
    Calculate checksum as the sum of all bytes,
    keeping only the lower 8 bits.
    """
    return sum(data_bytes) & 0xFF


def get_ch1_data():
    HEAD = 0xB0
    COMMAND = 0x34
    CHECKSUM = 0xe4
    packet = bytes([HEAD, COMMAND, CHECKSUM])
    ser.write(packet)
    response = bytearray()
    response = hxRead(6)
    if len(response) == 6:
#    print(f'{int.from_bytes(response[5:],"big")} should equal {calc_checksum(response[0:5])} from {response[0:5]}')
      if int.from_bytes(response[5:],"big") == calc_checksum(response[0:5]):
        ADCdata = int.from_bytes(response[1:5], byteorder='big', signed=True)
        return ADCdata
      else :
        print("Cheksum error\n")
    else :
      return -1

def read_weight_data():
   HEAD = 0xB0
   COMMAND = 0x31
   CHECKSUM = 0xe1
   packet = bytes([HEAD, COMMAND, CHECKSUM])
   ser.write(packet)
   response = bytearray()
   response = hxRead(8)
   if len(response) == 8:
#      print(f'{int.from_bytes(response[7:],"big")} should equal {calc_checksum(response[0:7])} from {response[0:5]}')
      if int.from_bytes(response[7:],"big") == calc_checksum(response[0:7]):
        intWeight = int.from_bytes(response[3:7], byteorder='big', signed=True)
        return intWeight
      else :
        print("Cheksum error\n")
   else :
      return -1


def write_zero_cal():
  HEAD = 0xB0
  COMMAND = 0x32
  CHECKSUM = 0xe2
  packet = bytes([HEAD, COMMAND, CHECKSUM])
  ser.write(packet)
  response = bytearray()
  response = hxRead(3)
  if response[1] == 50:
    print("Zero calibration Ok")

def write_50gr_cal():
  HEAD = 0xB0
  COMMAND = 0x33
  UNIT = 0x01  # in gr
  cal_weight = 50  # 50 in units gr 
  WEIGHT = cal_weight.to_bytes(4, byteorder='big', signed=True) 
  CHECKSUM = calc_checksum([HEAD, COMMAND, UNIT] + list(WEIGHT))
  packet = bytes([HEAD, COMMAND, UNIT]) + WEIGHT + bytes([CHECKSUM])
  ser.write(packet)
  response = bytearray()
  response = hxRead(3)
  if response[1] == 51:
    print("50gr calibration Ok")

def main():
  write_zero_cal()
  time.sleep(1)
  print("Place weight 50gr")
  time.sleep(4)
  write_50gr_cal()
  time.sleep(1)
  while True:
    print(f'Weight is {read_weight_data()/100:.3f} gr')
    time.sleep(1)

  ser.close()


if __name__ == "__main__":
    main()
