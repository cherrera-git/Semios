########################################################################################################################
# Written by: Rishi Uppal
# Date: April 13, 2022
# Module:
# This module makes calls to ST101 via R2485 interface.
# Requires global_vars.py for all libraries
########################################################################################################################


from global_vars import *
import global_vars as gv
import alias_label


wm_master_list = 'wm_master_id_list.csv'
wm_master_copy = 'wm_master_copy.csv'
wm_used_list = 'wm_used.csv'


# scan QR on boron module
def boron_qr_scan():
    barcode = input('\nUsing barcode scanner, scan QR/barcode of unit under test: ')
    test_dict_out['qr_scan_id'] = barcode
    if barcode == '' or None:
        print(input('No barcode scanned in, press ENTER to scan in proper barcode'))
        boron_qr_scan()
    return


# print label
def print_label():
    label.print_label(test_dict_out['alias'])
    pass


def get_new_id():
    pass


def manual_label_check():
    #TODO open image of label location
    pass


# scan in label QR (eg WM1234) inside plastic
def label_scan():
    label = input('\nUsing barcode scanner, scan QR/barcode of the label inside of enclosure: ')
    test_dict_out['alias'] = label
    if barcode == '' or None:
        print(input('No barcode scanned in, press ENTER to scan in proper barcode'))
        label_scan()
    return


def list_check():
    pass


