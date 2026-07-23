########################################################################################################################
# Written by: Rishi Uppal (Patched 2026)
# Module: boron_control.py
# This module uses USB comms with Particle Boron to make built in calls for base metrics (id, connection, etc..)
# Requires global_vars.py for all libraries
########################################################################################################################
import serial
import time
import subprocess
import re

from global_vars import *
import global_vars as gv


class Boron(object):

    def __init__(self):
        self.boron_id = None
        self.ping = None
        self.cell_cloud_status = None
        self.id = None
        self.listen_mode = None
        self.ser = None

    # Scan all com ports for boron module
    def connect(self):
        no_dev = 'No devices found'
        out = subprocess.run(['particle', 'usb', 'list'], capture_output=True)
        out_str = out.stdout.decode('utf-8')
        
        if no_dev in out_str:
            logging.error('BORON: ' + str(ConnectionError))
            gv.boron_conn = False
            return
        else:
            # Safely search the output string for exactly 24 hexadecimal characters
            match = re.search(r'([0-9a-fA-F]{24})', out_str)
            
            if match:
                self.id = match.group(1)
            else:
                print(colored('Error: Could not extract Device ID from CLI output.', 'red'))
                gv.boron_conn = False
                return

            if debug is True:
                print(self.id)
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
                return False
            else:
                if debug is True:
                    print('In dfu mode')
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
        if out_str not in str(out):
            if debug is True:
                print('listen mode not working')
            self.listen_mode = False
        else:
            if debug is True:
                print('In listening mode')
            self.listen_mode = True

    # Check boron cloud status
    def cloud_status(self):
        no_conn = 'disconnected'
        yes_conn = 'connected'
        out = subprocess.run(['particle', 'usb', 'cloud-status', self.id], capture_output=True)
        out = out.stdout.decode('utf-8')
        gv.cell_cloud_status = str(out)
        
        if gv.debug is True:
            print('This is from Boron: ' + str(out))
            print(repr(out))
            print(type(out))
            print(len(out))
            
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
            
            # Check for success OR if it already exists (in case it worked in the background)
            if pass_string in stdout_str or "already exists" in stdout_str.lower():
                print(colored(pass_string, 'green'))
                return 
            else:
                print(colored(f'Particle Cloud processing... retrying in 5 seconds... ({retries} attempts left)', 'yellow'))
                time.sleep(5)
                retries -= 1
                
        # If it fails 3 times in a row, print the actual Particle CLI error for debugging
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
