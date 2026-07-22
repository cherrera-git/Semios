########################################################################################################################
# Written by: Rishi Uppal
# Date: April 12, 2022
# Module: boron_control.py
# This module uses USB comms with Particle Boron to make built in calls for base metrics (id, connection, etc..)
# Requires global_vars.py for all libraries
########################################################################################################################
import serial
import time
import subprocess

from global_vars import *
import global_vars as gv


class Boron(object):

    def __init__(self):
        self.boron_id = None
        # self.baud = 115200
        # self.ports = list(serial.tools.list_ports.comports())
        self.ping = None
        self.cell_cloud_status = None
        self.id = None
        self.listen_mode = None
        self.ser = None

    # Scan all com ports for boron module
    def connect(self):
        no_dev = 'No devices found'
        out = subprocess.run(['particle', 'usb', 'list'], capture_output=True)
        out = out.stdout
        if no_dev in str(out):
            logging.error('BORON: ' + str(ConnectionError))
            gv.boron_conn = False
            return
        else:
            out = str(out)
            out = out[2:-3]
            out = out.split(' ')
            self.id = out[2][1:-1]
            if debug is True:
                print(id)
            test_dict_out['particle_id'] = self.id
            print(colored('\nBoron found, using CLI\n', 'green'))
            gv.boron_conn = True
            return

    # Put boron into dfu mode
    def dfu(self, state):
        if debug is True:
            print('Put in DFU Mode')
        if state is True:
            out_str = 'Done.'
            out = subprocess.run(['particle', 'usb', 'dfu'], capture_output=True)
            out = out.stdout
            if out_str not in str(out):
                if debug is True:
                    print('dfu connection not working')
                # gv.dfu_mode = False
                # print(colored('Boron dfu mode not working', 'red'))
                return False
            else:
                if debug is True:
                    print('In dfu mode')
                # gv.dfu_mode = True
                # print(colored('Boron in dfu mode', 'green'))
                return True
        if state is False:
            out_str = 'Done.'
            out = subprocess.run(['particle', 'usb', 'reset'], capture_output=True)
            out = out.stdout
            print(out)
            if out_str not in str(out):
                print('dfu connection not working')
                return
            else:
                print('In normal mode')

    def put_in_listen_mode(self):
        if debug is True:
            print('Put in Listen Mode')
        out_str = 'Done.'
        out = subprocess.run(['particle', 'usb', 'start-listening'], capture_output=True)
        out = out.stdout
        # print(out)
        if out_str not in str(out):
            if debug is True:
                print('listen mode not working')
            self.listen_mode = False
            # print(colored('Boron listen mode not working', 'red'))
        else:
            if debug is True:
                print('In listening mode')
            self.listen_mode = True
            # print(colored('Boron in listen mode', 'green'))

    # Check boron cloud status
    def cloud_status(self):
        no_conn = 'disconnected'
        yes_conn = 'connected'
        # try_con = 'connecting'
        out = subprocess.run(['particle', 'usb', 'cloud-status', self.id], capture_output=True)
        # time.sleep(1)
        out = out.stdout.decode('utf-8')
        # print('This is boron out: ' + str(out))
        gv.cell_cloud_status = str(out)
        if gv.debug is True:
            print('This is from Boron: ' + str(out))
            print(repr(out))
            print(type(out))
            print(len(out))
            # print(repr(yes_conn))
            # print(type(yes_conn))
        # if gv.cell_cloud_status == no_conn:
        #     print(colored('disconnected from cloud, trying again....', 'yellow'))
        #     gv.cell_cloud_status = False
        #     return
        # if gv.cell_cloud_status == yes_conn:
        #     print(colored('connected to cloud', 'green'))
        #     gv.cell_cloud_status = True
        #     return
        if len(out) == 21:
            gv.cell_cloud_status = False
            return
        if len(out) == 18:
            gv.cell_cloud_status = True
            return
        else:
            print(colored('trying to connect to cloud', 'yellow'))
            gv.cloud_status = False

    # Add device to particle cloud
    def add_dev(self, product, id):
        pass_string = 'Success!'
        retries = 3
        
        while retries > 0:
            out = subprocess.run(['particle', 'product', 'device', 'add', product, id], capture_output=True)
            stdout_str = out.stdout.decode('utf-8')
            
            if pass_string in stdout_str or "already exists" in stdout_str.lower():
                print(colored('Success!', 'green'))
                return  # Exit function successfully
            else:
                print(colored(f'Particle Cloud processing... retrying in 5 seconds... ({retries} attempts left)', 'yellow'))
                time.sleep(5)
                retries -= 1
                
        # If it fails 3 times in a row, then print the actual hard failure
        print(colored('Adding device to product failed', 'red'))
        print(colored(f"API Error details: {stdout_str}", 'red'))

    # Upload FW using usb comms
    def usb_fw_upload(self, file):
        pass_string = 'Flash success'
        print(colored('\nFlashing file to Boron', 'blue'))
        out = subprocess.run(['particle', 'flash', '--usb', file, ' -v'], capture_output=True)
        out = out.stdout
        if pass_string in out.decode('utf-8'):
            print(colored(pass_string, 'green'))
        else:
            print(colored('Flash failed', 'red'))
        # print(out)

    # TODO update cmd to add in OS ver.  Very important!!
    # Update OS on Boron
    def run_update(self, os_ver):
        out = subprocess.run(['particle', 'usb', 'update', os_ver, ' -v'], capture_output=True)
        out = out.stdout
        print(out)

    # finish setup
    def setup_done(self):
        pass_string = 'Done'
        out = subprocess.run(['particle', 'usb', 'setup-done'], capture_output=True)
        out = out.stdout
        print(repr(out))
        if pass_string in out.decode('utf-8'):
            print(colored('Setup done', 'green'))
        else:
            print(colored('Setup failed', 'red'))
