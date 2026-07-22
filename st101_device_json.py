########################################################################################################################
# Written by: Rishi Uppal
# Date: August 14, 2022
# Module: st101_device_json.py
# This module creates JSON files for each test
# Requires global_vars.py for all libraries
########################################################################################################################

import json
import global_vars as gv
import global_vars
from termcolor import colored
import gcs_uploader_st101
import gcs_uploader_QC_pass
import os

local_path = r'st101_device_json_files/'
directory = os.path.dirname(local_path)

try:
    os.stat(directory)
except:
    os.mkdir(directory)


def make_json():

    file = open(local_path + str(gv.qr) + '-' + str(int(gv.end_time)) + '.json', 'w')

    json.dump(gv.test_dict_out, file, indent=4, sort_keys=True)

    file.close()

    fileName = str(file)
    fileName = fileName.split('/')
    fileName = fileName[1].split(',')
    fileName = (fileName[0])[0:-29]

    print(colored('\nJSON file ' + fileName + ' created\n', 'yellow'))

    if gv.test_dict_out['test_pass'] is True:
        print('Sent to admin')
        gcs_uploader_QC_pass.gcs_upload(fileName)   # uploads to file to bucket which auto creates device in altrac admin portal   
    gcs_uploader_st101.gcs_upload(fileName)      # normal ingest pipeline
    # print('Sent to GCP')