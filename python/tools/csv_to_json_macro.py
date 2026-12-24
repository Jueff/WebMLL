# Datei-Version: 1.00 (2026-12-24) - csv_to_json_macro.py
# ----------------------------------------------------------------------------------------------
# Name:           csv_to_json_macro.py
# Path:           tools/csv_to_json_macro.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Version 6.66 (Issue 241, Schritt D): die CSV-Datei wird als Parameter angegeben statt über ein Tk-Fenster
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
import csv
import os
import json
import sys

def replace_chars(key):
    
    value = csvdict[key]
    value = value.replace("“","'")
    value = value.replace("”","'")
    value = value.replace("|","\n")
    value = value.replace("„","'")
    value = value.replace("“","'")
    csvdict[key] = value

def create_macro_str(macro):
    
    if macro != "":
        macro = macro.replace (" ","")
    
        macropartlist = macro.split("(")
               
        macroname = macropartlist[0]
        
        if len(macropartlist)==2:
        
            params = macropartlist[1]
            params = params [:-1] # remove ")"
            paramlist = params.split(",")
        else:
            paramlist = []
        
        macro_str = macroname
        
        for param in paramlist:
            macro_str = macro_str + "{"+param+"},"
        
        # delete last ","
        macro_str = macro_str[:-1] + ")"
        
    else:
        macro_str = ""
        paramlist = []
    
    return macro_str, paramlist
    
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
    reader = csv.DictReader(open(filepath,"r"),delimiter=";")
    for line in reader:
        
        csvdict=dict(line)
        for key in csvdict:
            replace_chars(key)
            
        macro_str, paramlist = create_macro_str(csvdict["Macro"])
        
        csvdict["MacroStr"] = macro_str
        csvdict["Params"] = paramlist
        
        macro=csvdict.get("Name","")
        if macro:
            jsondict[macro]=csvdict
 
#print(jsondict)   
filename, file_extension = os.path.splitext(filepath)

json_filename = filename+ ".json"

saveDicttoFile(json_filename,jsondict)



    
                       
