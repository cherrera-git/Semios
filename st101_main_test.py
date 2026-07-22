########################################################################################################################
# Written by: Rishi Uppal
# Date: August 12, 2022
# Module: st101_main_test.py
# This module runs the main test for the ST101 in production
# Requires global_vars.py for all libraries
########################################################################################################################

import time
from test_calls import *
import global_vars as gv
import st101_device_json as st_json


def test_init():
    print(colored('******** Welcome to Altrac/Semios ST101 Test and Production Jig ********', 'cyan'))
    while gv.entry is None or gv.entry is False:
        manf_oper()
        check_operator_input()
    comms_init()    # only init comms to micropy
    get_jig_info()


def test_start():
    while 1:
        print(colored('\n\n\nPlease follow the steps below:', 'yellow'))
        print(colored('\n1. Plug 12-pin connector into ST101', 'blue'))
        print(colored('2. Plug USB micro into Boron module inside of ST101', 'blue'))
        print(colored('3. Plug in lithium battery into Boron module', 'blue'))
        print(colored('4. Plug in temperature sensor', 'blue'))
        qr_scan()
        alias_scan()
        enter_scans()
        gv.start_time = time.time()
        dut_pwr_state(True)
        # st_obj.boron_serial_connect()
        while gv.boron_conn is None or gv.boron_conn is False or len(gv.test_dict_out['particle_id']) != 24:
            bor_obj.connect()

        # connecting to cloud to provision Boron
        # tinker_upload()
        # time.sleep(20)  # time to allow for cloud conneciton
        # check_cell_connection()
        # TODO add in a check for cloud connection

        # continue with normal test
        os_update()
        test_fw_upload()
        st_obj.connect()

        # taking these two metrics prior to connecting to cell network
        get_imei()
        get_iccid()

        # cloud connection and test #1
        # connect_to_cloud()
        # check_cell_connection()

        # cloud connection and test #2
        # cell_init()
        # print(colored('\nConnecting to cell network, will check signal later in test\n', 'white'))

        if gv.rs485_st101_conn is False:
            input(colored('No ST101 found, please check connection and press ENTER to try again', 'red'))
            dut_pwr_state(False)
            st_obj.close_serial()
            bor_obj.dfu(False)
            test_start()
        get_v_in()
        get_batt()
        test_out1()
        get_fw_ver()
        get_os_ver()
        test_in1()
        test_in2()
        test_in3()
        test_vr_in()
        get_temperature()
        test_light_sense()
        get_rtc()
        get_prod_id()
        test_pwr_out()
        get_watchdog()
        # get_cell_signal()
        gv.end_time = time.time()
        test_time()
        if debug is True:
            print(gv.test_dict_out)
        full_test_check()
        if test_dict_out['test_pass'] is True:
            add_dev_to_particle()
            if debug is True:
                print('adding device to particle')
        else:
            print(colored('\nTest has failed due to the following: ', 'red'))
            pass_test = 0
            fail_test = 0
            keys = test_dict_out.keys()

            for key, value in test_dict_out.items():
                if value is True:
                    pass_test = pass_test + 1
                if value is False:
                    fail_test = fail_test + 1

            # print("p: " + str(pass_test))
            # print("f: " + str(fail_test))

            if pass_test == 2:
                pass

            if fail_test > 0:
                for key, value in test_dict_out.items():
                    if value is False:
                        fail_dict.update({key: False})
                        if key in keys and key != 'full_test_pass':
                            print(colored('Failure on ' + str(key), 'red'))

        st_json.make_json()
        st_obj.close_serial()
        dut_pwr_state(False)
        fail_dict.clear()
        reset_globals()
        print(colored('************* Test Complete *************', 'magenta'))
        print(colored('\nPlease get another ST101 device for testing\n\n\n', 'white'))


# manual entry of manufacturer
def manf_oper():
    Manufacturer = input('\n\nPlease enter the manufacturer name: ')
    Operator = input('Please enter the operator name: ')
    if Manufacturer == '':
        print(colored("\n\n!!!!!Please do not leave any blank entry!!!!!", 'yellow'))
        manf_oper()
    elif Operator == '':
        print(colored('\n!!!!!Please do not leave any blank entry!!!!!', 'yellow'))
        manf_oper()
    else:
        gv.manufacturer = Manufacturer.upper()
        gv.operator = Operator.upper()
    # check_operator_input()


# total test time
def test_time():
    tot_time = gv.end_time - gv.start_time
    gv.test_dict_out['takt_time(sec)'] = float(("%.2f" % tot_time))


# manual entry of operator at CM
def check_operator_input():
    print("Manufacturer name:", gv.manufacturer)
    print("Operator name:", gv.operator)
    check_input = input('\nIs this correct(Y/N): ')
    check_input = check_input.upper()
    if check_input == 'N':
        gv.entry = False
    elif check_input == 'Y':
        gv.entry = True
        gv.test_dict_out['manufacturer'] = gv.manufacturer
        gv.test_dict_out['operator'] = gv.operator
        return
    elif check_input != 'Y' or check_input != 'N':
        print(colored('\n!!!!!Enter Valid Input!!!!!\n', 'yellow'))
        check_operator_input()


# scan in QR of Boron module
def qr_scan():
    gv.qr_id = input(colored('\nWhen steps 1 to 4 are complete, please scan QR code on Boron radio: ', 'white'))
    if len(gv.qr_id) != 31:
        print(colored('Scan in correct QR (Boron QR)', 'yellow'))
        qr_scan()
    # qr_id = qr_id.replace(' ', '-')
    # gv.test_dict_out['qr_scan_id'] = qr_id
    # qr_id = qr_id.split('-')
    # gv.qr = qr_id[0]


# scan in WM# from plastic
def alias_scan():
    gv.alias = input(colored('\n.....please also scan in Alias QR on inside of front cover: ', 'white'))
    if len(gv.alias) != 14:
        print(colored('Scan in correct QR (label on box)', 'yellow'))
        alias_scan()
    # gv.test_dict_out['device_id'] = gv.alias


# enter scans into dict
def enter_scans():
     qr_id = gv.qr_id.replace(' ', '-')
     gv.test_dict_out['qr_scan_id'] = qr_id
     qr_id = gv.qr_id.split(' ')
     gv.qr = qr_id[0]
     gv.test_dict_out['device_id'] = gv.alias


test_init()
test_start()
# while gv.boron_conn is None or gv.boron_conn is False:
#     bor_obj.connect()
# tinker_upload()
# # time.sleep(30)
# check_cell_connection()
# print(test_dict_out)