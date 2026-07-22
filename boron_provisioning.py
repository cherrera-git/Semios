########################################################################################################################
# Written by: Rishi Uppal
# Date: April 12, 2022
# Module: boron_provisioning.py
# This module uses USB comms with Particle Boron to provision to particle cloud
# Requires global_vars.py for all libraries
########################################################################################################################

import time
from test_calls import *
import global_vars as gv

print(colored('This program will provision Boron modems prior to testing of ST101 device'))

while 1:
    print(colored('\n\n\nPlease follow the steps below:', 'yellow'))
    print(colored('\n1. Plug USB micro into Boron module inside of ST101', 'blue'))
    print(colored('2. Plug in lithium battery into Boron module', 'blue'))
    input(colored('\nWhen all steps completed, press ENTER to provision Boron modem', 'yellow'))
    # input('Connect USB and battery to Boron.  Press ENTER to continue')
    bor_obj.connect()
    # input('Find?')
    add_dev_to_particle()
    # input('Add?')
    os_update()
    # input('update?')
    tinker_upload()
    print(colored('\nUnit is provisioning, unplug UCB and proceed to next Boron', 'green'))