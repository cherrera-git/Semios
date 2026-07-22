########################################################################################################################
# Written by: Rishi Uppal
# Date: April 13, 2022
# Module: st101_control.py
# This module makes calls to ST101 via R2485 interface.
# Requires global_vars.py for all libraries
########################################################################################################################
import time

import serial

from global_vars import *
import global_vars as gv


ser_del = 0.5  # serial delay


class ST101(object):

    def __init__(self):
        self.baud = 115200
        self.ports = list(serial.tools.list_ports.comports())
        self.ping = None
        self.ser = None
        self.port = None
        self.boron_ser = None
        self.init_connection = None
        # self.check_reset = 'Gibberish'
        self.reset = None
        self.reset_string = '[sys.power] WARN: Disabled by configuration'
        self.ping_string1 = 'Altrac ST101 wind machine application'
        self.ping_string2 = 'Reset Reason: '
        self.console_cmd = '!altrac'
        self.err_cmd = 'Start'
        self.exp_resp = 'Console enabled'

    def connect(self):
        # ping_string1 = 'Altrac ST101 wind machine application'
        # ping_string2 = 'Reset Reason: '
        # console_cmd = '!altrac'
        # err_cmd = 'Start'
        # exp_resp = 'Console enabled'
        self.ser = serial.Serial(rs485_port, self.baud, timeout=0)
        self.ping = ''
        count = 0
        while self.ping == '' or count < 10:
            # print('here')
            # print(count)
            self.ping = self.ser.read(100)
            self.ping = self.ping.decode('utf-8')
            time.sleep(ser_del)
            if debug is True:
                print('This is ping: ' + str(self.ping))
                print(type(self.ping))
            if self.ping_string1 in str(self.ping) or self.ping_string2 in str(self.ping):
                print(colored('\nST101 connected, initiating console...', 'green'))
                gv.rs485_st101_conn = True
                # time.sleep(ser_del)
                self.make_call(self.console_cmd, self.exp_resp)#, len(self.exp_resp))
                print(colored('\n....connected to console', 'green'))
                self.init_connection = True
                # time.sleep(ser_del)
                return
            if self.err_cmd in str(self.ping):
                logging.error('ST101: ' + str(ConnectionError))
                gv.rs485_st101_conn = False
                print('issue')
                return
            # time.sleep(0.5)
            count += 1

    # make calls to ST101
    def make_call(self, call_str, est_reply, time_delay=ser_del):
        reply = None
        waiting = 0
        count = 0
        call_str = str.encode(call_str + '\r')
        print(call_str)
        self.ser.flushInput()
        self.ser.flushOutput()
        self.ser.write(call_str)
        time.sleep(ser_del)
        if debug is True:
            print('count: ' + str(count))
            print('waiting: ' + str(waiting))
        while waiting == 0 and count < 15 and 'particle' not in str(call_str):
            waiting = self.ser.in_waiting
            time.sleep(ser_del)
            if debug is True:
                print('count: ' + str(count))
                print('waiting: ' + str(waiting))
            if count == 15:
                print('max counts reached')
                self.make_call(call_str, est_reply)
            count += 1
        reply = self.ser.read(150)
        reply = reply.decode('utf-8')
        call_str = call_str.decode('utf-8')
        if debug is True:
            print('call string2: ' + str(call_str))
            print('This is reply2: ' + str(reply))
            print('refine: ' + str(call_str[:-4]))
        # if self.ping_string1 in reply:
        #     print(colored('\nST1010 connected, initiating console...', 'green'))
        #     gv.rs485_st101_conn = True
        #     time.sleep(ser_del)
        #     self.make_call(self.console_cmd, self.exp_resp, len(self.exp_resp))
        #     print(colored('....connected to console', 'green'))
        #     self.init_connection = True
        #     # time.sleep(ser_del)
        #     return
        if est_reply in reply:  # call_str[:-4] in reply or
            gv.st101_return = reply
            if debug is True:
                print('st_ack')
                print("This is the reply3: " + str(reply))
                print(type(reply))
                print('st 101 reply : ' + str(gv.st101_return))
            return reply
        # elif call_str in error_strings or call_str is None:
        #     print('call str: ' + str(call_str))
        #     self.make_call()
        else:
            if debug is True:
                print('st_error: ')
            logging.error('ST101: CALL_FAIL')
            call_str = call_str.replace('\r', '')
            # print('redo call str: ' + str(call_str))
            gv.st101_return = None
            self.make_call(call_str, est_reply)
            # return errno.ESRCH

    # close port
    def close_serial(self):
        self.ser.close()


    # connect to serial output
    def boron_serial_connect(self):
        self.boron_ser = serial.Serial(self.port, timeout=0)
        if debug is True:
            print('Connecting to boron serially')
            print(self.boron_ser)

    # close serial comms to boron
    def boron_serial_close(self):
        self.boron_ser.close()

    # # calls for in1
    # def test_in1(self):
    #     string = 'in_1'
    #     in_calls = []
    #     for key in call_dict.keys():
    #         if string in key:
    #             if debug is True:
    #                 print(key)
    #                 print(str(type(key)))
    #             in_calls.append(key)
    #     count = 0
    #     while len(in_calls) > count:
    #         call_str = str.encode(in_calls[count] + '\r\n')
    #         self.ser.write(call_str)
    #         time.sleep(ser_del)
    #         reply = self.ser.read(40)
    #         test_val = reply.decode('utf-8')
    #         if debug is True:
    #             print('this is reply: ' + str(test_val))
    #         if test_val is None:
    #             print('Error: Do something')  # TODO error check here
    #         test_val = test_val.split('\r\n')   # Break this part out into the main test code
    #         test_val = test_val[1].split('=')
    #         test_val = float(test_val[1])
    #         if tolerance_dict[in_calls[count]][0] > test_val > tolerance_dict[in_calls[count]][1]:
    #             print(colored('Test for ' + in_calls[count] + ' Passed', 'green'))
    #             test_dict_out[in_calls[count]] = test_val
    #             test_dict_out[in_calls[count] + '_pass'] = True
    #         else:
    #             print(colored('Test for ' + in_calls[count] + ' Failed', 'red'))
    #             test_dict_out[in_calls[count]] = test_val
    #             test_dict_out[in_calls[count] + '_pass'] = False
    #             test_dict_out[string + '_pass'] = False
    #         count += 1
    #         if test_dict_out[string + '_pass'] is None:
    #             test_dict_out[string + '_pass'] = True


# x = ST101()