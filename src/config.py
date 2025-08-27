# -*- coding: utf-8 -*-
# config.py
import os
import random
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta

# ========================
# CONFIGURACION DE RUTAS
# ========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ========================
# ZONA HORARIA CHILE
# ========================
TZ = ZoneInfo("America/Santiago")

def hora_actual_chile():
    return datetime.now(TZ).strftime("%H:%M")

# ========================
# CONFIGURACION DE IA
# ========================
GEMINI_API_URL = os.getenv("GEMINI_API_URL", "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "#aca_tu_api_key_gemini")

PROMPT_FRASE = """
aca tu prompt para generar frases
"""

# ========================
# CONFIGURACION INSTAGRAM
# ========================
IG_USERNAME = os.getenv("IG_USERNAME", "#aca_tu_usuario_instagram")
IG_PASSWORD = os.getenv("IG_PASSWORD", "#aca_tu_contrasena_instagram")
SUBIR_A_HISTORIA = 1  # 1 si quieres subir tambien a historia

# ========================
# GOOGLE SHEETS CONFIG
# ========================
FRASES_ID = os.getenv("FRASES_ID", "#aca_tu_id_hoja_frases")
PENDIENTES_ID = os.getenv("PENDIENTES_ID", "#aca_tu_id_hoja_pendientes")

# ========================
# VECES DE PUBLICACION AL DIA
# ========================
VECES_PUBLICACION = 2   # ejemplo: 2 veces por dia

# Rango de publicacion (hora inicio y fin)
HORA_INICIO = 8   # 08:00
HORA_FIN = 23     # 23:00

def generar_horas_publicacion():
    """Genera horas aleatorias entre hora actual (o HORA_INICIO) y HORA_FIN"""
    ahora = datetime.now(TZ)
    horas = []
    
    # Determinar la hora de inicio (maximo entre hora actual y HORA_INICIO)
    if ahora.hour < HORA_INICIO:
        # Si es antes de HORA_INICIO, empezar desde HORA_INICIO
        inicio = ahora.replace(hour=HORA_INICIO, minute=0, second=0, microsecond=0)
    else:
        # Si es después de HORA_INICIO, empezar desde ahora + 1 minuto (para evitar hora actual)
        inicio = ahora.replace(second=0, microsecond=0) + timedelta(minutes=1)
    
    # Hora fin del dia
    fin = ahora.replace(hour=HORA_FIN, minute=0, second=0, microsecond=0)
    
    # Si ya pasó la hora fin, usar el día siguiente
    if inicio > fin:
        inicio = inicio.replace(day=inicio.day + 1, hour=HORA_INICIO)
        fin = fin.replace(day=fin.day + 1)
    
    # Calcular segundos disponibles
    segundos_disponibles = int((fin - inicio).total_seconds())
    
    if segundos_disponibles <= 0:
        # No hay tiempo disponible hoy, programar para mañana
        inicio = inicio.replace(day=inicio.day + 1, hour=HORA_INICIO)
        fin = fin.replace(day=fin.day + 1)
        segundos_disponibles = int((fin - inicio).total_seconds())
    
    # Generar horas aleatorias
    for _ in range(VECES_PUBLICACION):
        if segundos_disponibles <= 0:
            break
            
        segundos_random = random.randint(0, segundos_disponibles)
        hora_random = inicio + timedelta(seconds=segundos_random)
        horas.append(hora_random.strftime("%H:%M"))
    
    return sorted(horas)

HORAS_PUBLICACION = generar_horas_publicacion()

# ========================
# MODO DE PRUEBA
# ========================
MODO_PRUEBA = os.getenv("MODO_PRUEBA", "False").lower() == "true"

# ========================
# HASHTAGS PREDEFINIDOS
# ========================
HASHTAGS = "#parejas #frases #fyp #paratiiiiiii #amor #reflexiones #humor"

# ========================
# RUTAS ABSOLUTAS
# ========================
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
PLANTILLA_IMG = os.path.join(ASSETS_DIR, 'plantilla.png')
EXCEL_FILE = os.path.join(BASE_DIR, 'frases.xlsx')
PENDIENTES_FILE = os.path.join(BASE_DIR, 'pendientes.xlsx')

# Ruta al archivo de credenciales de Google Sheets
SECRETS_DIR = os.path.join(BASE_DIR, 'secrets')
CREDENTIALS_FILE = os.path.join(SECRETS_DIR, 'google_credentials.json')

# ========================
# CATEGORIAS PERMITIDAS
# ========================
CATEGORIAS = ["no es necesario pero para darle contexto a la IA, puedes elegir entre: Amor y Relaciones, Humor y Sarcasmo, Reflexiones, Random"]