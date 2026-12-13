# Datei-Version: 1.01 (2026-12-11) - timeline_pictures.py
# Name: timeline_pictures.py
# Path: _web/timeline_pictures.py
# Version: 1.01
# Last Update: 2026-12-11
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01 2026-12-11 moosbewohner: Bildpositionen als Spalten merken; Verschieben, Ersetzen und Löschen berücksichtigen.
#   1.00 2026-12-04 moosbewohner: Bilder rechts anfügen, einzeln entfernen und am selben Platz ersetzen.

from pathlib import Path  # v1.00
from uuid import uuid4  # v1.00
import shutil  # v1.00

def picture_columns(page,ws):  # v1.01
    stored=(getattr(ws,'persistent_controls_dict',None) or {}).get('timeline_picture_columns',{})  # v1.01
    stored=stored if isinstance(stored,dict) else {}  # v1.01
    return {str(shape.Name):stored.get(str(shape.Name),2+2*i) if isinstance(stored.get(str(shape.Name),2+2*i),int) and stored.get(str(shape.Name),2+2*i)>0 else 2+2*i for i,shape in enumerate(sorted(page.pictures_of(ws),key=lambda shape:float(shape.Left)))}  # v1.01

def move_picture(page,ws,picture,direction):  # v1.01
    if direction not in (-1,1) or not any(shape is picture for shape in page.pictures_of(ws)):return False  # v1.01
    columns=picture_columns(page,ws);key=str(picture.Name);target=columns[key]+direction  # v1.01
    if target<1 or target in [column for name,column in columns.items() if name!=key]:return False  # v1.01
    columns[key]=target  # v1.01
    ws.persistent_controls_dict['timeline_picture_columns']=columns  # v1.01
    ws.tksheet.persistent_controls_dict=ws.persistent_controls_dict  # v1.01
    ws.sheet_was_modified(None)  # v1.01
    return True  # v1.01

def insert_picture(page, ws, path, replace=None):  # v1.00
    previous=list(page.pictures_of(ws))  # v1.00
    columns=picture_columns(page,ws) if 'timeline_picture_columns' in (getattr(ws,'persistent_controls_dict',None) or {}) else None  # v1.01
    if replace is not None and not any(s is replace for s in previous):  # v1.00
        return False  # v1.00
    page.insert_picture(ws,path)  # v1.00
    added=[s for s in page.pictures_of(ws) if not any(s is old for old in previous)]  # v1.00
    if len(added)!=1:  # v1.00
        raise RuntimeError('Bild konnte nicht eindeutig eingefügt werden.')  # v1.00
    picture=added[0]  # v1.00
    if any(str(s.Name)==str(picture.Name) for s in previous):  # v1.00
        source=Path(picture.Name)  # v1.00
        destination=source.with_name(source.stem+"_"+uuid4().hex+source.suffix)  # v1.00
        shutil.copy2(source,destination)  # v1.00
        picture.Name=str(destination)  # v1.00
    if replace is not None:  # v1.00
        index=next(i for i,s in enumerate(ws.shapelist) if s is replace)  # v1.00
        picture.Left=replace.Left  # v1.00
        picture.Top=replace.Top  # v1.00
        ws.shapelist.remove(picture)  # v1.00
        ws.shapelist[index]=picture  # v1.00
    elif previous:  # v1.00
        picture.Left=max(float(s.Left)+max(1,float(s.Width)) for s in previous)+1  # v1.00
    if columns is not None:  # v1.01
        columns[str(picture.Name)]=columns.pop(str(replace.Name)) if replace is not None else max(columns.values(),default=0)+2  # v1.01
        ws.persistent_controls_dict['timeline_picture_columns']=columns  # v1.01
    page.sync_pictures(ws)  # v1.00
    return True  # v1.00

def delete_picture(page, ws, picture):  # v1.00
    index=next((i for i,s in enumerate(ws.shapelist) if s is picture),None)  # v1.00
    if index is None or not any(s is picture for s in page.pictures_of(ws)):  # v1.00
        return False  # v1.00
    del ws.shapelist[index]  # v1.00
    columns=(getattr(ws,'persistent_controls_dict',None) or {}).get('timeline_picture_columns')  # v1.01
    if isinstance(columns,dict):columns.pop(str(picture.Name),None)  # v1.01
    page.sync_pictures(ws)  # v1.00
    return True  # v1.00
