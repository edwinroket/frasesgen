# -*- coding: utf-8 -*-
# utils_gsheet.py
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import os
from config import CREDENTIALS_FILE

# IDs de tus hojas
FRASES_ID = "1MtIRr_RVxIHXF5GBWxS-Pr420kRHWH3AnObCeg2FxQI"
PENDIENTES_ID = "1FxQ4B3l_ty_oFFOj0j5AUc9NuHQgZzF8pm4u0lWrvuM"

def get_client():
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
    return gspread.authorize(creds)

# ============= FRASES ====================
def obtener_frases():
    client = get_client()
    sheet = client.open_by_key(FRASES_ID).sheet1
    return sheet.get_all_records()

def guardar_frase(frase, categoria):
    client = get_client()
    sheet = client.open_by_key(FRASES_ID).sheet1
    filas = sheet.get_all_records()
    next_id = max([f.get("ID_historia", 0) for f in filas], default=0) + 1
    nueva_fila = [next_id, frase, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), categoria]
    sheet.append_row(nueva_fila)
    return next_id

# ============= PENDIENTES ====================
def obtener_pendiente():
    client = get_client()
    sheet = client.open_by_key(PENDIENTES_ID).sheet1
    for f in sheet.get_all_records():
        if str(f.get("publicado", "0")) == "0":
            return f
    return None

def marcar_publicada(id_historia):
    client = get_client()
    sheet = client.open_by_key(PENDIENTES_ID).sheet1
    celdas = sheet.findall(str(id_historia))
    if not celdas:
        return
    row = celdas[0].row
    sheet.update_cell(row, 5, 1)

def eliminar_pendiente(id_historia):
    client = get_client()
    sheet = client.open_by_key(PENDIENTES_ID).sheet1
    celdas = sheet.findall(str(id_historia))
    if not celdas:
        return False
    row = celdas[0].row
    sheet.delete_rows(row)
    return True

def mover_pendiente_a_frases(frase_dict):
    """Guarda la frase pendiente en FRASES y la elimina de PENDIENTES"""
    if not frase_dict:
        return
    frase = frase_dict["frase"]
    categoria = frase_dict["categoria"]
    id_historia = frase_dict["ID_historia"]
    # Guardar en FRASES
    guardar_frase(frase, categoria)
    # Eliminar de PENDIENTES
    eliminar_pendiente(id_historia)
