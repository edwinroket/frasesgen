# -*- coding: utf-8 -*-
# generar_frase.py
import os
import random
import json
import requests
import pandas as pd
from datetime import datetime
import config

def obtener_frases_anteriores():
    """Obtiene todas las frases anteriores del Excel"""
    if not os.path.exists(config.EXCEL_FILE):
        return []
    
    df = pd.read_excel(config.EXCEL_FILE)
    if df.empty or 'frase' not in df.columns:
        return []
    
    return df.to_dict('records')

def generar_frase_inspirada():
    """
    Genera nueva frase inspirada en anteriores pero diferente
    """
    frases_anteriores = obtener_frases_anteriores()
    
    if frases_anteriores:
        # Seleccionar una categoria aleatoria
        categoria_seleccionada = random.choice(["Amor y Relaciones", "Humor y Sarcasmo", "Reflexiones", "Random"])
        
        # Filtrar frases por categoria seleccionada
        frases_categoria = [f for f in frases_anteriores if f.get('categoria', '') == categoria_seleccionada]
        
        # Si no hay suficientes en esa categoria, tomar de todas
        frases_muestra = frases_categoria if len(frases_categoria) >= 3 else frases_anteriores
        
        frases_inspiracion = random.sample(frases_muestra, min(3, len(frases_muestra)))
        contexto = "\n".join(f"- {f['frase']}" for f in frases_inspiracion)
        
        prompt = (
            f"{config.PROMPT_FRASE}\n\n"
            f"Frases anteriores como referencia (NO REPETIR):\n{contexto}\n\n"
            f"Crea una NUEVA frase con estilo similar a la categoria '{categoria_seleccionada}' "
            "pero original y diferente a las mostradas."
        )
    else:
        categoria_seleccionada = random.choice(["Amor y Relaciones", "Humor y Sarcasmo", "Reflexiones", "Random"])
        prompt = config.PROMPT_FRASE

    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "topP": 0.8
        }
    }

    url = f"{config.GEMINI_API_URL}?key={config.GEMINI_API_KEY}"
    response = requests.post(url, headers=headers, data=json.dumps(payload))

    if response.status_code != 200:
        raise Exception(f"Error en la API ({response.status_code}): {response.text}")

    data = response.json()
    try:
        frase = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        
        if frases_anteriores and any(f['frase'].lower() == frase.lower() for f in frases_anteriores):
            return generar_frase_inspirada()
            
        return frase, categoria_seleccionada
    except (KeyError, IndexError):
        raise Exception(f"Error en respuesta API: {json.dumps(data, indent=2)}")

def guardar_en_excel(frase, categoria):
    """
    Guarda frase en Excel con ID secuencial
    """
    excel_path = config.EXCEL_FILE
    id_historia = 1

    if os.path.exists(excel_path):
        df = pd.read_excel(excel_path)
        if not df.empty and 'ID_historia' in df.columns:
            id_historia = df['ID_historia'].max() + 1

    nueva_fila = pd.DataFrame([{
        "ID_historia": id_historia,
        "frase": frase,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "categoria": categoria
    }])

    if os.path.exists(excel_path):
        df = pd.read_excel(excel_path)
        df = pd.concat([df, nueva_fila], ignore_index=True)
    else:
        df = nueva_fila

    df.to_excel(excel_path, index=False)
    print(f"[OK] Frase guardada en {excel_path} con ID: {id_historia}")
    return id_historia

if __name__ == "__main__":
    print("[*] Generando frase inspirada...")
    frase, categoria = generar_frase_inspirada()
    print(f"[+] Frase generada: {frase}")
    print(f"[+] Categoria: {categoria}")
    guardar_en_excel(frase, categoria)