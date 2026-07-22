########################################################################################################################
# Written by: Rishi Uppal
# Date: April 7, 2022
# Module: micropy_control.py
# This module makes direct calls to micropy_sd_fw running on micropy via serial comms
# Requires global_vars.py for all libraries
########################################################################################################################
import time

from global_vars import *
import global_vars as gv

ser_del = 0.5  # serial delay
ERROR_1 = 'Communication error with module, please check connection and try again'

class Micropy(object):

    def __init__(self):
        self.baud = 115200
        self.ports = list(serial.tools.list_ports.comports())
        self.ping = None
        self.ser = None
        self.port = None
        self.micro_on = None
        self.led_on = None
        self.in1 = 'Y1'
        self.in2 = 'Y2'
        self.in3 = 'Y3'
        self.out1 = 'Y4'
        self.rpm = 'Y5'
        self.usb_pwr = 'Y7'
        self.dut_pwr = 'Y8'
        self.led_pwr = 'X9'
        self.dev_id = None
        self.dev_fw = None
        self.pin_init = None
        self.pout_dev = None
        self.rpm = None

    # Scan all com ports for micropy
    def connect(self):
        connected = []
        ping_string = 'here bud'
        # Re-fetch ports to ensure we see newly plugged in devices
        self.ports = list(serial.tools.list_ports.comports())
        for element in self.ports:
            connected.append(element.device)
        if debug is True:
            print("Connected COM ports: " + str(connected))
        num_ports = len(connected)
        x = 0 # Fixed loop condition for 0-indexed list

        ### Use this chunk to manually set COM port
        
        # self.port = gv.micropy_comm
        # self.ser = serial.Serial(self.port, self.baud, timeout=1)
        # print(self.ser)
        # gv.micropy_conn = True
        # self.init_pins()
        # self.write_pin('X9', True)
        # return

        while x < num_ports:
            self.port = str(connected[num_ports - 1])
            if debug is True:
                print(num_ports)
                print(self.port)
            print(colored('Checking port: ' + str(self.port) + ' for Test Micro', 'blue'))
            try:
                self.ser = serial.Serial(self.port, self.baud, timeout=1)
                string = str.encode('ping()\r\n')
                self.ser.write(string)
                time.sleep(ser_del)
                self.ping = self.ser.read(40)
                if debug is True:
                    print(self.ping)
                if ping_string in str(self.ping):
                    print(colored('\nUsing ' + self.port + ' for micropy communication', 'green'))
                    gv.micropy_conn = True
                    self.init_pins()
                    self.write_pin('X9', True)
                    return
                else:
                    # FIX: Close the port if it didn't respond with 'here bud'
                    self.ser.close()
            except Exception as e:
                logging.error('MICROPY: ' + str(e))
            num_ports -= 1
        
        # FIX: Ensure global is explicitly False if we iterated through all and found nothing
        gv.micropy_conn = False

    # Turns on 3.3V LED
    def micro_pwr(self, state):
        string = str.encode('led_ctrl(' + str(state) + ')\r\n')
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        self.led_on = self.ser.read(40)
        # add in error check

    # turn pins on/off micropy
    def write_pin(self, pin, state):
        string = str.encode('pin_state(' + "'" + pin + "'," + str(state) + ')\r\n')
        if debug is True:
            print('This is micro: ' + str(string))
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        reply = self.ser.read(40)
        if debug is True:
            print('mp reply: ' + str(reply))
        if reply is not None:
            if debug is True:
                print('mp_ack')
            return reply
        else:
            if debug is True:
                print('mp_error: ')
            logging.error('MICROPY: CALL_FAIL')
            return errno.ESRCH

    # read pin state
    def read_pin(self, pin):
        string = str.encode('pin_read(' + "'" + pin + "'" + ')\r')
        if debug is True:
            print('This is micro: ' + str(string))
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        reply = self.ser.read(40)
        if debug is True:
            print('This is pin state: ' + str(reply))
        if reply is not None:
            if debug is True:
                print('ack')
            return reply
        else:
            if debug is True:
                print('error: ')
            logging.error('MICROPY: CALL_FAIL')
            return errno.ESRCH

    # get mac/ID of micro
    def get_dev_mac(self):
        string = str.encode('get_id()\r\n')
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        self.dev_id = self.ser.read(40)
        print('This is ID: ' + str(self.dev_id))
        return self.dev_id

    # get fw version on micro
    def get_dev_fw(self):
        string = str.encode('get_fw()\r\n')
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        self.dev_fw = self.ser.read(40)
        return self.dev_fw

    # init pins
    def init_pins(self):
        string = str.encode('init_pins()\r\n')
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        self.pin_init = self.ser.read(40)
        return self.pin_init

    # get pout
    def pout(self):
        string = str.encode('pout_dev_read()\r\n')
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        self.pout_dev = self.ser.read(40)
        return self.pout_dev

    # turn on 100Hz pulse
    def rpm_out(self):
        string = str.encode('rpm_out()\r\n')
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(string)
        time.sleep(ser_del)
        self.rpm = self.ser.read(40)
        return self.rpm
