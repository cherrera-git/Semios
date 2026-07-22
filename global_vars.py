
import logging
import errno
import time
import serial
import serial.tools.list_ports
import pymcuprog
import subprocess
from termcolor import colored
import sys
import os
import importlib

# setup logging format  #TODO create new file each time code starts
logging.basicConfig(filename='ST101_test.log', filemode='w', format='%(asctime)s - %(message)s',
                    datefmt='%d-%b-%y %H:%M:%S')

# global debug variable
debug = True

# dict for failures to print out at end of test
fail_dict = {}

# global variables
micropy_conn = None
boron_conn = None
boron_serial_conn = None
rs485_st101_conn = None
st101_return = None
cell_cloud_status = None
# dfu_mode = None
# listen_mode = None
alias = None
qr_id = None
qr = None
entry = None
st_obj = None
bor_obj = None
mcpy_obj = None
start_time = None
end_time = None
manufacturer = None
operator = None
product_id = 16960
pn = 'ALT-ST101.3'

# FW version
fw_ver = 'v6012.bin' 

# Micropy comm port
micropy_port = 'COM15'

# RS485 comm port
rs485_port = 'COM19'

# Boron comm port
bor_comm = 'COM34'

# error strings
error_strings = [
    'button was pushed'
    'No connection to cloud'
]

# dict for returns on ST101 (Boron)
call_dict = {
    'v_in':None,
    'in1_1':None,
    'in1_2':None,
    'in1_3':None,
    'in1_4':None,
    'in2_1':None,
    'in2_2':None,
    'in2_3':None,
    'in2_4':None,
    'in3_1':None,
    'in3_2':None,
    'in3_3':None,
    'in3_4':None,
    'out1_1:1':None,
    'out1_1:0':None,
    'vr_in':None,
    'temperature':None,
    'watchdog':None,
    'rtc':None,
    'ping':None,
    'device_id':None
}

# tolerances
# format:   call_value: [upper_tol, lower_tol] (eg: 'v_in':[12.3,11.7])
tolerance_dict = {
    'v_in':[12.5,11.4],
    'in1_1':[3.40,3.20],
    'in1_2':[0.73,0.68],
    'in1_3':[3.35,3.10],
    'in1_4':[3.35,3.10],
    'in2_1':[3.40,3.20],
    'in2_2':[0.73,0.68],
    'in2_3':[3.35,3.10],
    'in2_4':[3.80,3.10],
    'in3_1':[3.40,3.20],
    'in3_2':[0.73,0.68],
    'in3_3':[3.35,3.10],
    'in3_4':[3.35,3.10],
    'rpm':[103,97],
    'temperature':[30,17],
    'cell_signal':120
}

# ST101 test results (JSON output)
test_dict_out = {
    'qr_scan_id':None,
    'particle_id': None,
    'IMEI_Number': None,
    'Prod_SIM_ICCID': None,
    'cell_signal': None,
    'cell_pass': None,
    'product_id': None,
    'device_id':None,
    'v_in_uut': None,
    'v_in_uut_pass': None,
    'pout_uut': None,
    'pout_uut_pass': None,
    'in1_1': None,
    'in1_2': None,
    'in1_3': None,
    'in1_4': None,
    'in1_1_pass': None,
    'in1_2_pass': None,
    'in1_3_pass': None,
    'in1_4_pass': None,
    'in1_pass': None,
    'in2_1': None,
    'in2_2': None,
    'in2_3': None,
    'in2_4': None,
    'in2_1_pass': None,
    'in2_2_pass': None,
    'in2_3_pass': None,
    'in2_4_pass': None,
    'in2_pass': None,
    'in3_1': None,
    'in3_2': None,
    'in3_3': None,
    'in3_4': None,
    'in3_1_pass': None,
    'in3_2_pass': None,
    'in3_3_pass': None,
    'in3_4_pass': None,
    'in3_pass': None,
    'out1_pass': None,
    'vr_in': None,
    'vr_in_pass': None,
    'temp_read': None,
    'temp_pass': None,
    'timestamp':None,
    'watchdog_pass': None,
    'light_sensor_pass': None,
    'rtc_pass': None,
    'battery': None,
    'battery_pass': None,
    'dut_fw_ver': None,
    'dut_os_ver': None,
    'jig_id': None,
    'micropy_fw_ver': None,
    'takt_time(sec)': None,
    'test_pass':None,
    'comment': None,
    'test_type': 'device',
    'PN': pn
}