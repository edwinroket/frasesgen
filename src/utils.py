# -*- coding: utf-8 -*-
# utils.py
import os
import pandas as pd
import datetime
import config

def log(mensaje, nivel="INFO"):
    hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("main.log", "a") as f:
        f.write(f"[{hora}] [{nivel}] {mensaje}\n")
    
    # Solo mostrar en consola los logs importantes
    if nivel in ["INFO", "WARNING", "ERROR"]:
        print(f"[{hora}] [{nivel}] {mensaje}", flush=True)
def asegurar_carpeta(ruta):
    os.makedirs(ruta, exist_ok=True)

def leer_excel_o_crear(ruta_excel, es_pendientes=False):
    """
    Lee un Excel. Si no existe, crea uno con encabezados predeterminados.
    Si es el de pendientes, incluye la columna 'publicado'.
    """
    if not os.path.exists(ruta_excel):
        log(f"Excel no encontrado. Creando nuevo: {ruta_excel}")
        if es_pendientes:
            columnas = ["ID_historia", "frase", "fecha", "categoria", "publicado"]
        else:
            columnas = ["ID_historia", "frase", "fecha", "categoria"]
        df = pd.DataFrame(columns=columnas)
        df.to_excel(ruta_excel, index=False)
        return df
    else:
        df = pd.read_excel(ruta_excel)
        # Asegurar columna 'publicado' si es pendientes
        if es_pendientes and "publicado" not in df.columns:
            df["publicado"] = 0
        return df

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        test_line = current_line + word + " "
        if draw.textsize(test_line, font=font)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line.strip())
            current_line = word + " "
    lines.append(current_line.strip())
    return lines

def agregar_fila_excel(ruta_excel, id_historia, frase, categoria):
    df = leer_excel_o_crear(ruta_excel)
    nuevo_registro = pd.DataFrame([{
        "ID_historia": id_historia,
        "frase": frase,
        "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "categoria": categoria
    }])
    df = pd.concat([df, nuevo_registro], ignore_index=True)
    df.to_excel(ruta_excel, index=False)
    log(f"Frase guardada en {ruta_excel}")

def obtener_ultima_fila_excel(ruta_excel):
    df = leer_excel_o_crear(ruta_excel)
    if df.empty:
        return None
    return df.iloc[-1]

# ========================
# NUEVAS FUNCIONES PENDIENTES
# ========================
def obtener_frase_pendiente(ruta_excel):
    df = leer_excel_o_crear(ruta_excel, es_pendientes=True)
    pendientes = df[df["publicado"] == 0]
    if pendientes.empty:
        return None
    return pendientes.iloc[0]

def marcar_como_publicada(ruta_excel, id_historia):
    df = leer_excel_o_crear(ruta_excel, es_pendientes=True)
    df.loc[df["ID_historia"] == id_historia, "publicado"] = 1
    df.to_excel(ruta_excel, index=False)
    log(f"Frase ID={id_historia} marcada como publicada en {ruta_excel}")

def mover_a_principal(fila, ruta_pendientes=config.PENDIENTES_FILE):
    """Mueve una frase publicada de pendientes.xlsx a frases.xlsx"""
    # 1. Agregar al Excel principal
    df_main = leer_excel_o_crear(config.EXCEL_FILE)
    nueva_fila = {
        "ID_historia": fila["ID_historia"],
        "frase": fila["frase"],
        "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "categoria": fila["categoria"]
    }
    df_main = pd.concat([df_main, pd.DataFrame([nueva_fila])], ignore_index=True)
    df_main.to_excel(config.EXCEL_FILE, index=False)
    log(f"Frase ID={fila['ID_historia']} movida a {config.EXCEL_FILE}")

    # 2. Eliminar de pendientes.xlsx
    df_pend = leer_excel_o_crear(ruta_pendientes, es_pendientes=True)
    df_pend = df_pend[df_pend["ID_historia"] != fila["ID_historia"]]
    df_pend.to_excel(ruta_pendientes, index=False)
    log(f"Frase ID={fila['ID_historia']} eliminada de {ruta_pendientes}")