# -*- coding: utf-8 -*-
#main.py
import time
from datetime import datetime
import utils
import config
from generar_frase import generar_frase_inspirada, guardar_en_excel
from render_frase import render_frase_en_imagen
from poster import main as publicar_en_instagram
from config import hora_actual_chile, generar_horas_publicacion
from utils_gsheet import obtener_pendiente, guardar_frase, mover_pendiente_a_frases


# Importar helpers de Google Sheets
from utils_gsheet import obtener_pendiente, guardar_frase, mover_pendiente_a_frases

# Variable global para almacenar el ultimo dia ejecutado
ultimo_dia = None

def esperar_hora():
    global ultimo_dia
    ahora = datetime.now(config.TZ)
    
    # Si es un nuevo dia, regenerar las horas de publicacion
    if ultimo_dia != ahora.date():
        utils.log("Nuevo dia detectado! Generando nuevas horas de publicacion...")
        config.HORAS_PUBLICACION = generar_horas_publicacion()
        ultimo_dia = ahora.date()
        utils.log(f"Horas programadas para hoy: {', '.join(config.HORAS_PUBLICACION)}")
    # Tambien regenerar si no hay horas programadas
    elif not config.HORAS_PUBLICACION:
        utils.log("No hay horas programadas. Generando nuevas...")
        config.HORAS_PUBLICACION = generar_horas_publicacion()
        utils.log(f"Horas programadas: {', '.join(config.HORAS_PUBLICACION)}")

    while True:
        hora_actual = hora_actual_chile()
        if hora_actual in config.HORAS_PUBLICACION:
            utils.log(f"Hora de publicacion alcanzada: {hora_actual}")
            config.HORAS_PUBLICACION.remove(hora_actual)
            return
        
        # Mostrar progreso cada 30 minutos
        ahora_completo = datetime.now(config.TZ)
        if ahora_completo.minute == 0 or ahora_completo.minute == 30:
            proxima_hora = config.HORAS_PUBLICACION[0] if config.HORAS_PUBLICACION else "FIN"
            utils.log(f"Esperando... Hora actual: {hora_actual} | Proxima: {proxima_hora}")
        
        time.sleep(60)

def flujo_publicacion():
    utils.log("Iniciando flujo de publicacion...")

    # 1. Revisar si hay frases pendientes
    frase_pendiente = obtener_pendiente()
    if frase_pendiente:
        id_historia = frase_pendiente["ID_historia"]
        frase = frase_pendiente["frase"]

        utils.log(f"Moviendo frase pendiente ID={id_historia} a historial...")
        mover_pendiente_a_frases(frase_pendiente)

        utils.log(f"Publicando frase pendiente ID={id_historia}")
        render_frase_en_imagen(frase)
        publicar_en_instagram()

        utils.log("Frase pendiente movida y publicada correctamente.")
        return

    # 2. Si no hay pendientes -> Generar nueva
    utils.log("Generando frase con IA...")
    frase, categoria = generar_frase_inspirada()
    guardar_en_excel(frase, categoria)
    guardar_frase(frase, categoria)

    utils.log("Creando imagen...")
    render_frase_en_imagen(frase)

    utils.log("Publicando en Instagram...")
    publicar_en_instagram()

    utils.log("Publicacion completada.")

def main():
    utils.log("Iniciando bot de publicaciones...")

    if config.MODO_PRUEBA:
        utils.log("Modo PRUEBA activo: solo se hara una publicacion inmediata.")
        flujo_publicacion()
        return

    # Inicializar las horas de publicacion al iniciar
    global ultimo_dia
    ultimo_dia = datetime.now(config.TZ).date()
    config.HORAS_PUBLICACION = generar_horas_publicacion()
    utils.log(f"Horas programadas desde ejecucion: {', '.join(config.HORAS_PUBLICACION)}")
    
    while True:
        esperar_hora()
        flujo_publicacion()
        utils.log("Publicacion completada. Esperando siguiente hora programada...")
        time.sleep(60)  # Evitar duplicados

if __name__ == "__main__":
    main()
