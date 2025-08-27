# -*- coding: utf-8 -*-
# render_frase.py
import os
import random
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import config

def render_frase_en_imagen(frase):
    """
    Genera imagen estilo captura con:
    - Texto negro que llena mejor el espacio
    - Alineacion aleatoria (izquierda/centro)
    - Blur mas fuerte
    - Ajuste automatico de tamano
    """
    try:
        # 1. Cargar plantilla 305x305
        if not os.path.exists(config.PLANTILLA_IMG):
            raise FileNotFoundError(f"Plantilla no encontrada: {config.PLANTILLA_IMG}")
        
        img = Image.open(config.PLANTILLA_IMG).convert("RGBA")
        img = img.resize((610, 610), Image.LANCZOS)  # Doble tamano para calidad
        draw = ImageDraw.Draw(img)
        width, height = img.size

        # 2. Configurar fuente
        base_size = 60  # Tamano inicial mas grande
        font_paths = [
            os.path.join(config.ASSETS_DIR, "fonts", "Arial.ttf"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf"
        ]
        
        font = None
        for path in font_paths:
            try:
                if os.path.exists(path):
                    font = ImageFont.truetype(path, base_size)
                    break
            except:
                continue
        
        if font is None:
            font = ImageFont.load_default()

        # 3. Alineacion aleatoria
        alineacion = random.choice(["left", "center"])
        margin = width * 0.1

        # 4. Ajustar texto para llenar espacio
        max_width = width - (2 * margin)
        wrapper = textwrap.TextWrapper(
            width=int(max_width / (base_size * 0.6)),
            break_long_words=True,
            replace_whitespace=False
        )
        
        lines = wrapper.wrap(frase)
        
        # Ajustar tamano para llenar verticalmente
        while True:
            total_height = len(lines) * (base_size * 1.4)
            if total_height <= height * 0.9 or base_size <= 30:
                break
            base_size -= 2
            font = ImageFont.truetype(font.path if hasattr(font, 'path') else font_paths[0], base_size)
            wrapper.width = int(max_width / (base_size * 0.6))
            lines = wrapper.wrap(frase)

        # 5. Posicionamiento
        y = (height - total_height) / 2

        # 6. Dibujar texto
        for line in lines:
            if alineacion == "center":
                text_width = draw.textlength(line, font=font)
                x = (width - text_width) / 2
            else:
                x = margin + random.randint(-10, 10)  # Pequena variacion
            
            # Texto principal negro
            draw.text((x, y), line, font=font, fill=(0, 0, 0, 255))
            y += base_size * 1.4

        # 7. Aplicar blur mas fuerte (siempre)
        img = img.filter(ImageFilter.GaussianBlur(radius=1.8))  # Aumentado a 2.5
        
        # Reducir a tamano original
        img = img.resize((305, 305), Image.LANCZOS)

        # 8. Guardar imagen
        output_path = os.path.join(config.OUTPUT_DIR, "resultado.png")
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        img.save(output_path, "PNG", quality=85)
        
        print(f"[EXITO] Imagen generada: {output_path}")
        return output_path

    except Exception as e:
        print(f"[ERROR] Error al crear imagen: {str(e)}")
        raise