########################################################################################################################
# Written by: Rishi Uppal
# Date: April 12, 2022
# Module: test_calls.py
# This module communicates with all modules to make test related calls
# Requires global_vars.py for all libraries
########################################################################################################################

import time
from global_vars import *
import global_vars as gv
import st101_control as st
import micropy_control as mp
import boron_control as bc
import re

st_obj = st.ST101()
bor_obj = bc.Boron()
mcpy_obj = mp.Micropy()

mp_del = 1
st_del = 1

in1_calls = []
in2_calls = []
in3_calls = []


# connect to ST101 (rs485), micropy and boron (particle)
def comms_init():
    # FIX: Continually attempt to connect until micropy_conn is True
    while not gv.micropy_conn:
        try:
            mcpy_obj.connect()
        except IOError as e:
            print('Error' + str(e))
        
        if not gv.micropy_conn:
            input(colored('\nNo Micropython Jig found on COM ports. Please check the USB connection and press ENTER to retry.', 'red'))


# make test call to ST101
def test_call(cmd_string):
    rtn = st_obj.make_call(cmd_string)
    if rtn is None or rtn == errno.ESRCH:
        print(colored('Error: no communication to ST101 device', 'red'))
        print(colored('\nPlease check connection and try again.  Test will restart'))
        return False
    else:
        return rtn


# get list of test calls for ST101
def test_cmd_str_lst():
    lst = call_dict.keys()
    lst = [*lst]
    return lst


# only test specific calls against predefined tolerances in 'global_vars.tolerance_dict'
def test_for_pass(cmd_string, value):
    test_dict_out[cmd_string] = value
    if cmd_string in tolerance_dict.keys():
        if tolerance_dict[cmd_string][0] > value > tolerance_dict[cmd_string][1]:
            print(colored('Test for ' + cmd_string + ' Passed', 'green'))
            call_dict[cmd_string] = False
        else:
            print(colored('Test for ' + cmd_string + ' Failed', 'red'))
            call_dict[cmd_string] = False


# turn on DUT and BoronUSB power
def dut_pwr_state(state):
    mcpy_obj.write_pin(mcpy_obj.dut_pwr, state)


# get test jig ID and FW version
def get_jig_info():
    print(colored('Getting jig info...', 'white'))
    time.sleep(0.5)
    mpy_ret = mcpy_obj.get_dev_mac()        # get MAC/ID of micropy module inside jig
    if debug is True:
        print('this is ret from py: ' + str(mpy_ret))
        
    # FIX: Replaced infinite recursion with a safe retry loop
    retries = 3
    while mpy_ret == b'' and retries > 0:
        print(colored('Failed to read Jig ID. Retrying...', 'yellow'))
        time.sleep(1)
        mpy_ret = mcpy_obj.get_dev_mac()
        retries -= 1
        
    if mpy_ret == b'':
        print(colored('CRITICAL: Could not read jig MAC address. Check Micropython firmware.', 'red'))
        return
        
    mpy_ret = mpy_ret.decode('ascii')
    mpy_ret = re.split("b|'\'", mpy_ret)
    mpy_ret = re.split("x|'\'|\r\n", mpy_ret[1])
    x = len(mpy_ret[3][:-1])
    if x != 9:
        print('MAC/ID not valid')       # This will need better error handling if errors occur
        return
    test_dict_out['jig_id'] = mpy_ret[3][:-1]       # insert MAD/ID into test json
    mpy_ret = mcpy_obj.get_dev_fw()         # get FW version on micropy
    mpy_ret = mpy_ret.decode('ascii')
    mpy_ret = re.split("b|\r\n", mpy_ret)
    x = len(mpy_ret[1][1:-1])
    if x != 5:
        print('Wrong FW version reported')
        return
    test_dict_out['micropy_fw_ver'] = mpy_ret[1][1:-1]      # insert micropy FW version into test json


# test out all 4 states of the In1 input
def test_in1():
    string = 'in1'
    in_calls = []       # dict of all calls relating to in1 from call_dict in global vars
    for key in call_dict.keys():
        if string in key:
            if debug is True:
                print(key)
                print(str(type(key)))
            in_calls.append(key)
    count = 0
    mpy_ret = mcpy_obj.write_pin(mcpy_obj.in1, True)        # turn on in1 reg
    # time.sleep(mp_del)
    if mpy_ret is None:  # TODO error check the return
        pass
    while len(in_calls) > count:
        time.sleep(0.5)
        call = in_calls[count]
        print(colored('Testing input ' + str(call) + '...', 'white'))
        st_obj.make_call(call, call)
        st_ret = gv.st101_return
        if debug is True:
            print('this is the call: ' + str(call))
            print('This is return: ' + str(st_ret))
        if st_ret is None or st_ret == (call + str('=0.00')):  # TODO error check if string is wrong and/or format
            st_obj.make_call(call, call)
            st_ret = gv.st101_return
        test_val = st_ret
        # if test_val is None:
        #     print('Error: Do something')  # TODO error check here
        # test_val = st_ret.split('\r\n')
        test_val = test_val.split('=')
        test_val = float(test_val[1])
        if debug is True:
            print('This is test val: ' + str(test_val))
        if tolerance_dict[in_calls[count]][0] > test_val > tolerance_dict[in_calls[count]][1]:
            print(colored('Test for ' + in_calls[count] + ' Passed', 'green'))
            test_dict_out[in_calls[count]] = test_val
            test_dict_out[in_calls[count] + '_pass'] = True
        else:
            print(colored('Test for ' + in_calls[count] + ' Failed', 'red'))
            test_dict_out[in_calls[count]] = test_val
            test_dict_out[in_calls[count] + '_pass'] = False
            test_dict_out[string + '_pass'] = False
        if test_dict_out[string + '_pass'] is None:
            test_dict_out[string + '_pass'] = True
        count += 1
    mpy_ret = mcpy_obj.write_pin(mcpy_obj.in1, False)
    if mpy_ret is None:  #TODO error check the return
        pass


# test out all 4 states of the In2 input
def test_in2():
    string = 'in2'
    in_calls = []       # dict of all calls relating to in3 from call_dict in global vars
    for key in call_dict.keys():
        if string in key:
            if debug is True:
                print(key)
                print(str(type(key)))
            in_calls.append(key)
    count = 0
    mpy_ret = mcpy_obj.write_pin(mcpy_obj.in2, True)        # turn on in1 reg
    # time.sleep(mp_del)
    if mpy_ret is None:  #TODO error check the return
        pass
    while len(in_calls) > count:
        call = in_calls[count]
        print(colored('Testing input ' + str(call) + '...', 'white'))
        st_obj.make_call(call, call)
        st_ret = gv.st101_return
        if debug is True:
            print('this is the call: ' + str(call))
            print('This is st_return: ' + str(st_ret))
        if st_ret is None or st_ret == '':  # TODO error check if string is wrong and/or format
            pass
        test_val = st_ret
        if debug is True:
            print('this is reply: ' + str(test_val))
        # if test_val is None:
        #     print('Error: Do something')  # TODO error check here
        # test_val = st_ret.split('\r\n')
        test_val = test_val.split('=')
        test_val = float(test_val[1])
        if debug is True:
            print('This is test val: ' + str(test_val))
        if tolerance_dict[in_calls[count]][0] > test_val > tolerance_dict[in_calls[count]][1]:
            print(colored('Test for ' + in_calls[count] + ' Passed', 'green'))
            test_dict_out[in_calls[count]] = test_val
            test_dict_out[in_calls[count] + '_pass'] = True
        else:
            print(colored('Test for ' + in_calls[count] + ' Failed', 'red'))
            test_dict_out[in_calls[count]] = test_val
            test_dict_out[in_calls[count] + '_pass'] = False
            test_dict_out[string + '_pass'] = False
        if test_dict_out[string + '_pass'] is None:
            test_dict_out[string + '_pass'] = True
        count += 1
    mpy_ret = mcpy_obj.write_pin(mcpy_obj.in2, False)
    if mpy_ret is None:  #TODO error check the return
        pass


# test out all 4 states of the In3 input
def test_in3():
    string = 'in3'
    in_calls = []       # dict of all calls relating to in3 from call_dict in global vars
    for key in call_dict.keys():
        if string in key:
            if debug is True:
                print(key)
                print(str(type(key)))
            in_calls.append(key)
    count = 0
    mpy_ret = mcpy_obj.write_pin(mcpy_obj.in3, True)        # turn on in1 reg
    time.sleep(mp_del)
    if mpy_ret is None:  #TODO error check the return
        pass
    while len(in_calls) > count:
        call = in_calls[count]
        print(colored('Testing input ' + str(call) + '...', 'white'))
        st_obj.make_call(call, call)
        st_ret = gv.st101_return
        if debug is True:
            print('this is the call: ' + str(call))
            print('This is st_return: ' + str(st_ret))
        if st_ret is None:  #TODO error check if string is wrong and/or format
            pass
        test_val = st_ret
        if debug is True:
            print('this is reply: ' + str(test_val))
        # if test_val is None:
        #     print('Error: Do something')  # TODO error check here
        # test_val = st_ret.split('\r\n')
        test_val = test_val.split('=')
        test_val = float(test_val[1])
        if debug is True:
            print('This is test val: ' + str(test_val))
        if tolerance_dict[in_calls[count]][0] > test_val > tolerance_dict[in_calls[count]][1]:
            print(colored('Test for ' + in_calls[count] + ' Passed', 'green'))
            test_dict_out[in_calls[count]] = test_val
            test_dict_out[in_calls[count] + '_pass'] = True
        else:
            print(colored('Test for ' + in_calls[count] + ' Failed', 'red'))
            test_dict_out[in_calls[count]] = test_val
            test_dict_out[in_calls[count] + '_pass'] = False
            test_dict_out[string + '_pass'] = False
        if test_dict_out[string + '_pass'] is None:
            test_dict_out[string + '_pass'] = True
        count += 1
    mpy_ret = mcpy_obj.write_pin(mcpy_obj.in3, False)
    if mpy_ret is None:  #TODO error check the return
        pass


# test out1 to make sure open collector works
def test_out1():
    print(colored('Testing out1 open collector...', 'white'))
    out1_on = 'out1_1:1'
    out1_off = 'out1_1:0'
    est_reply = 'out1'
    state_pattern = ['0', '1']
    test_state_pattern = []
    # read initial state of out1 (Should be True)
    # mpy_ret = mcpy_obj.read_pin(mcpy_obj.out1)
    # mpy_ret = mpy_ret.decode('utf-8')
    # mpy_ret = mpy_ret.split('\r\n')
    # mpy_ret = mpy_ret[1]
    # test_state_pattern.append(mpy_ret)
    # enable out1_1 and measure out1 state (Should be False)
    st_obj.make_call(out1_on, est_reply)
    mpy_ret = mcpy_obj.read_pin(mcpy_obj.out1)
    mpy_ret = mpy_ret.decode('utf-8')
    mpy_ret = mpy_ret.split('\r\n')
    mpy_ret = mpy_ret[1]
    test_state_pattern.append(mpy_ret)
    # disable out1_1 and measure out1 state (Should be True)
    st_obj.make_call(out1_off, est_reply)
    mpy_ret = mcpy_obj.read_pin(mcpy_obj.out1)
    mpy_ret = mpy_ret.decode('utf-8')
    mpy_ret = mpy_ret.split('\r\n')
    mpy_ret = mpy_ret[1]
    test_state_pattern.append(mpy_ret)
    if debug is True:
        print('State pattern: ' + str(test_state_pattern))
    if state_pattern == test_state_pattern:
        test_dict_out['out1_pass'] = True
        print(colored('Test for out1 passed', 'green'))
    else:
        test_dict_out['out1_pass'] = False
        print(colored('Test for out1 failed', 'red'))


# test light sensor
def test_light_sense():
    print(colored('Testing light sensor...', 'white'))
    read_sensor = 'light_sense'
    # state_pattern = ['0', '1']
    # test_state_pattern = []
    st_obj.make_call(read_sensor, read_sensor)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = st_ret[1].replace('\r\n', '')
    # test_state_pattern.append(st_ret)
    # input(colored('Close ST101 lid gently (Do not pinch USB cable), p.  Press ENTER to continue', 'yellow'))
    # st_obj.make_call(read_sensor, read_sensor)
    # st_ret = gv.st101_return
    # st_ret = st_ret.split('=')
    # st_ret = st_ret[1].replace('\r\n', '')
    # test_state_pattern.append(st_ret)
    if debug is True:
        print('st_ret : ' + str(st_ret) + str(type(st_ret)))
    if st_ret == '0':
        test_dict_out['light_sensor_pass'] = True
        print(colored('Test for light sensor passed', 'green'))
    else:
        test_dict_out['light_sensor_pass'] = False
        print(colored('Test for light sensor failed', 'red'))


# test vr_in 100MHz input (for rpm reading from engine)
def test_vr_in():
    print(colored('Testing RPM input...', 'white'))
    vr_in_read = 'vr_in'
    mpy_ret = mcpy_obj.rpm_out()
    time.sleep(2)
    if mpy_ret is None:  #TODO error check the return (state should be 0)
        pass
    st_obj.make_call(vr_in_read, vr_in_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = float(st_ret[1])
    if tolerance_dict['rpm'][0] > st_ret > tolerance_dict['rpm'][1]:
        print(colored('RPM reading passed', 'green'))
        test_dict_out['vr_in'] = st_ret
        test_dict_out['vr_in_pass'] = True
    else:
        print(colored('RPM reading failed', 'red'))
        test_dict_out['vr_in'] = st_ret
        test_dict_out['vr_in_pass'] = False
    return


# read power out from st101
def test_pwr_out():
    print(colored('Measuring pout line...', 'white'))
    mpy_ret = mcpy_obj.pout()
    time.sleep(mp_del)
    if mpy_ret == b'':  #TODO error check the return (state should be 0)
        test_pwr_out()
    if debug is True:
        print(mpy_ret)
    mpy_ret = mpy_ret.decode('utf-8')
    mpy_ret = mpy_ret.split('\r\n')
    mpy_ret = float(mpy_ret[1])
    mpy_ret = (mpy_ret * (3.33 / 4095)) * 11.1
    if tolerance_dict['v_in'][0] > mpy_ret > tolerance_dict['v_in'][1]:
        print(colored('Pout reading passed', 'green'))
        test_dict_out['pout_uut'] = float(("%.2f" % mpy_ret))
        test_dict_out['pout_uut_pass'] = True
    else:
        print(colored('Pout reading failed', 'red'))
        test_dict_out['pout_uut'] = float(("%.2f" % mpy_ret))
        test_dict_out['pout_uut_pass'] = False
    return


# read v_in from st101
def get_v_in():
    print(colored('Testing input voltage to ST101...'))
    v_in_read = 'v_in'
    st_obj.make_call(v_in_read, v_in_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = float(st_ret[1].replace('\r\n', ''))
    if tolerance_dict['v_in'][0] > st_ret > tolerance_dict['v_in'][1]:
        print(colored('V_in reading passed', 'green'))
        test_dict_out['v_in_uut'] = st_ret
        test_dict_out['v_in_uut_pass'] = True
    else:
        print(colored('V_in reading failed', 'red'))
        test_dict_out['v_in_uut'] = st_ret
        test_dict_out['v_in_uut_pass'] = False
    return


# get battery reading
def get_batt():
    print(colored('Reading battery...'))
    battery_read = 'battery'
    batt_thres = 3  # 3V as low threshold
    st_obj.make_call(battery_read, battery_read)
    st_ret = gv.st101_return
    # print(repr(st_ret))
    st_ret = st_ret.split('\r\n')
    st_ret = st_ret[1].split('=')
    if float(st_ret[1]) > batt_thres:
        print(colored('Battery reading passed', 'green'))
        test_dict_out['battery'] = float(st_ret[1])
        test_dict_out['battery_pass'] = True
    else:
        print(colored('Battery reading failed', 'red'))
        test_dict_out['battery'] = float(st_ret[1])
        test_dict_out['battery_pass'] = False
    return


# get rtc reading
def get_rtc():
    print(colored('Testing RTC...'))
    rtc_test = 'rtc'
    st_obj.make_call(rtc_test, rtc_test)
    st_ret = gv.st101_return
    # print(type(st_ret))
    st_ret = st_ret.split('=')
    st_ret = float(st_ret[1].replace('\r\n', ''))
    if st_ret == 1:
        print(colored('RTC reading passed', 'green'))
        test_dict_out['rtc_pass'] = True
    else:
        print(colored('RTC reading failed', 'red'))
        test_dict_out['rtc_pass'] = False
    return


# get watchdog reading
def get_watchdog():
    print(colored('Testing watchdog...'))
    watchdog_test = 'watchdog'
    st_obj.make_call(watchdog_test, watchdog_test)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = float(st_ret[1].replace('\r\n', ''))
    if st_ret == 1:
        print(colored('Watchdog reading passed', 'green'))
        test_dict_out['watchdog_pass'] = True
    else:
        print(colored('Watchdog reading failed', 'red'))
        test_dict_out['watchdog_pass'] = False
    return


# get temp reading
def get_temperature():
    print(colored('Reading temperature...'))
    temperature_read = 'temperature'
    st_obj.make_call(temperature_read, temperature_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = float(st_ret[1].replace('\r\n', ''))
    if tolerance_dict['temperature'][0] > st_ret > tolerance_dict['temperature'][1]:
        print(colored('Temperature reading passed', 'green'))
        test_dict_out['temp_read'] = st_ret
        test_dict_out['temp_pass'] = True
    else:
        print(colored('Temperature reading failed', 'red'))
        test_dict_out['temp_read'] = st_ret
        test_dict_out['temp_pass'] = False
    return


# add device to product
def add_dev_to_particle():
    # print(colored('Adding ST101 device to Altrac product ' + str(test_dict_out['product_id']) + '...', 'blue'))
    # bor_obj.add_dev(test_dict_out['product_id'],test_dict_out['particle_id'])
    print(colored('Adding ST101 device to Altrac product ' + str(product_id), 'blue'))
    bor_obj.add_dev(str(product_id), test_dict_out['particle_id'])


# get iccid from Boron
def get_iccid():
    iccid_read = 'iccid'
    st_obj.make_call(iccid_read, iccid_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    try:
        st_ret = int(st_ret[1].replace('\r\n', ''))
        # if len(st_ret) != 20:
            # get_iccid()
        test_dict_out['Prod_SIM_ICCID'] = st_ret
    except:
        get_iccid()



# get imei from Boron
def get_imei():
    imei_read = 'imei'
    st_obj.make_call(imei_read, imei_read)
    st_ret = gv.st101_return
    print('This is the STreturn: ' + str(st_ret) + str(type(st_ret)))
    st_ret = st_ret.split('=')
    # print(st_ret)
    try:
        st_ret = int(st_ret[1].replace('\r\n', ''))
        # if len(st_ret) != 15:
        #     get_imei()
        print('This is st after mod: ' + str(st_ret))
        # print(type(st_ret))
        test_dict_out['IMEI_Number'] = st_ret
    except:
        get_imei()


# get FW version from Boron
def get_fw_ver():
    fw_ver_read = 'fw_ver'
    st_obj.make_call(fw_ver_read, fw_ver_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = st_ret[1].replace('\r\n', '')
    test_dict_out['dut_fw_ver'] = st_ret


# get OS version from Boron
def get_os_ver():
    os_ver_read = 'os_ver'
    st_obj.make_call(os_ver_read, os_ver_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = st_ret[1].replace('\r\n', '')
    test_dict_out['dut_os_ver'] = st_ret


# get product id
def get_prod_id():
    prod_id_read = 'product_id'
    st_obj.make_call(prod_id_read, prod_id_read)
    st_ret = gv.st101_return
    st_ret = st_ret.split('=')
    st_ret = st_ret[1].replace('\r\n', '')
    test_dict_out['product_id'] = st_ret


# connect to particle cloud
def connect_to_cloud():
    print(colored('Connecting to particle cloud...', 'white'))
    connect = 'particle'
    st_obj.make_call(connect, '')


# check for any failures and display them to operator
def full_test_check():
    test_pass = all(x is not False for x in test_dict_out.values())
    if test_pass is True:
        gv.test_dict_out['test_pass'] = True
        print(colored('\n\n***** Test for ' + str(gv.test_dict_out['device_id']) + ' passed *****', 'green'))
        test_dict_out['timestamp'] = int(gv.end_time)
    else:
        gv.test_dict_out['test_pass'] = False
        print(colored('\n\n***** Test for ' + str(gv.test_dict_out['device_id']) + ' failed *****', 'red'))
        test_dict_out['timestamp'] = int(gv.end_time)


# reset globals after each test
def reset_globals():
    # mpy_conn = gv.micropy_conn
    # rs485_conn = gv.rs485_st101_conn
    # mpy_obj = gv.mcpy_obj
    mp_fw = gv.test_dict_out['micropy_fw_ver']
    jig_id = gv.test_dict_out['jig_id']
    # manf = gv.manufacturer
    # oper = gv.operator
    # print(test_dict_out)
    # importlib.reload(gv)

    for key in test_dict_out.keys():
        test_dict_out[key] = None


    # gv.micropy_conn = mpy_conn
    # gv.rs485_st101_conn = rs485_conn
    # gv.mcpy_obj = mpy_obj
    gv.test_dict_out['micropy_fw_ver'] = mp_fw
    gv.test_dict_out['jig_id'] = jig_id
    gv.boron_conn = None
    gv.test_dict_out['manufacturer'] = gv.manufacturer
    gv.test_dict_out['operator'] = gv.operator
    gv.test_dict_out['PN'] = gv.pn
    gv.test_dict_out['test_type'] = 'device'
    # print(test_dict_out)
    pass


# upload test FW
def test_fw_upload():
    print(colored('\nFlashing FW to Boron', 'white'))
    # dfu_mode = None
    # while dfu_mode is None or dfu_mode is False:
    #     dfu_mode = bor_obj.dfu(True)
    #     print('This is dfu: ' + str(dfu_mode))
    # time.sleep(2)
    # bor_obj.usb_fw_upload('ST101_Boron_test_code/v6008.bin')
    bor_obj.usb_fw_upload('ST101_Boron_test_code/' + gv.fw_ver)


# upload tinker (particle test FW which connects to cloud automatically)
def tinker_upload():
    # add_dev_to_particle()
    print(colored('\nProvisioning Boron.  This might take a minute or two...', 'yellow'))

    # Removed DFU as OS update will go into DFU
    '''
    # dfu_mode = None       
    # while dfu_mode is None or dfu_mode is False:
    #     dfu_mode = bor_obj.dfu(True)
    '''

    bor_obj.usb_fw_upload('tinker')
    time.sleep(1)
    bor_obj.setup_done()


# update OS on Boron
def os_update():
    print(colored('\nFlashing OS to Boron', 'white'))
    dfu_mode = None
    while dfu_mode is None or dfu_mode is False:
        dfu_mode = bor_obj.dfu(True)
        # print('This is dfu: ' + str(dfu_mode))
    # time.sleep(2)
    bor_obj.usb_fw_upload('ST101_Boron_test_code/boron-system-part1@4.0.2.bin')


# check if Boron connected to particle cloud
def check_cell_connection():
    print(colored('\nChecking particle cloud connectivity...', 'white'))
    # bor_obj.put_in_listen_mode()
    # bor_obj.dfu(True)
    # bor_obj.usb_fw_upload('tinker')
    # time.sleep(10)
    count = 0
    tries =30
    status = None
    while count < tries and status is not True:
        if gv.debug is True:
            print('count: ' + str(count))
            print('This is status: ' + str(status))
        status = gv.cell_cloud_status
        bor_obj.cloud_status()
        count += 1
    # if debug is True:
    #     print('count: ' + str(count))
    #     print('This is staus: ' + str(status))
    if status is True:
        print(colored('\nconnected to cloud', 'green'))
        gv.test_dict_out['cell_pass'] = True
    if status is False:
        print(colored('\ncould not connect to cloud', 'red'))
        gv.test_dict_out['cell_pass'] = False


# get cell signal on Boron
def get_cell_signal():
    print(colored('Getting cell signal...'))
    cell_init_call = 'cell_signal'
    st_ret = 0.00
    count = 0
    tries = 60
    while count < tries and abs(st_ret) == 0.00:
        st_obj.make_call(cell_init_call, cell_init_call)
        st_ret = gv.st101_return
        st_ret = st_ret.split('=')
        st_ret = float(st_ret[1].replace('\r\n', ''))
        print('this is st: ' + str(st_ret) + str(type(st_ret)))
        print('This is the count: ' + str(count))
        time.sleep(0.5)
        count += 1
    if abs(st_ret) < tolerance_dict['cell_signal'] and st_ret != 0.00:
        print(colored('Cell signal passed', 'green'))
        test_dict_out['cell_signal'] = st_ret
        test_dict_out['cell_pass'] = True
    else:
        print(colored('Cell signal failed', 'red'))
        test_dict_out['cell_signal'] = st_ret
        test_dict_out['cell_pass'] = False
    return


# initiate cell on Boron
def cell_init():
    # print(colored('Connecting to cell network...', 'white'))
    connect = 'cell'
    st_obj.make_call(connect, '')
