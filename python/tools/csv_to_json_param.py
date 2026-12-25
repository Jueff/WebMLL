# Datei-Version: 1.00 (2026-12-24) - csv_to_json_param.py
# ----------------------------------------------------------------------------------------------
# Name:           csv_to_json_param.py
# Path:           tools/csv_to_json_param.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Version 6.66 (Issue 241, Schritt D): die CSV-Datei wird als Parameter angegeben statt über ein Tk-Fenster
# ----------------------------------------------------------------------------------------------
import csv
import os
import json
import sys

def saveDicttoFile(filepath, dict):

    try:
        with open(filepath, 'w', encoding='utf8') as outfile:
            json.dump(dict, outfile, ensure_ascii=False, indent=4)
    except:
        pass


if len(sys.argv) != 2:
    sys.exit("Aufruf: python " + os.path.basename(sys.argv[0]) + " <Datei.csv>")
filepath = sys.argv[1]
if filepath:
    jsondict = {}
    reader = csv.DictReader(open(filepath,"r"),delimiter=",")
    for line in reader:
        csvdict=dict(line)
        key=csvdict.get("ParName","")
        if key:
            jsondict[key]=csvdict
    
filename, file_extension = os.path.splitext(filepath)

json_filename = filename+ ".json"

saveDicttoFile(json_filename,jsondict)



    
                       
