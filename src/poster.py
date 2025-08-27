# -*- coding: utf-8 -*-
# poster.py
import os
import time
import config
import utils
from instagrapi import Client
from instagrapi.exceptions import ClientError, LoginRequired
from instagrapi.types import StoryLink
from PIL import Image, ImageDraw

class InstagramManager:
    def __init__(self):
        self.client = Client()
        self.session_file = os.path.join(config.BASE_DIR, 'instagram_session.json')

    def load_session(self):
        if os.path.exists(self.session_file):
            try:
                self.client.load_settings(self.session_file)
                utils.log("Sesion cargada desde archivo")
                return True
            except Exception as e:
                utils.log(f"Error cargando sesion: {e}")
        return False

    def save_session(self):
        try:
            self.client.dump_settings(self.session_file)
            utils.log("Sesion guardada exitosamente")
        except Exception as e:
            utils.log(f"Error guardando sesion: {str(e)}")

    def validate_session(self):
        try:
            self.client.user_info_by_username(config.IG_USERNAME)
            return True
        except Exception as e:
            utils.log(f"Sesion invalida o expirada: {e}")
            return False

    def login(self):
        try:
            if self.load_session():
                if self.validate_session():
                    utils.log("Sesion valida, login exitoso")
                    return True
                else:
                    utils.log("Sesion cargada pero invalida, se intentara login completo")

            utils.log("Intentando login completo...")
            self.client.login(config.IG_USERNAME, config.IG_PASSWORD)
            self.save_session()
            utils.log("Login completo OK y sesion guardada")
            return True
        except Exception as e:
            utils.log(f"Error en login: {str(e)}")
            return False

    def retry_upload(self, upload_func, *args, max_retries=3, delay=5, **kwargs):
        for intento in range(1, max_retries + 1):
            try:
                return upload_func(*args, **kwargs)
            except Exception as e:
                utils.log(f"Error en intento {intento}/{max_retries}: {str(e)}")
                if intento < max_retries:
                    tiempo = delay * intento
                    utils.log(f"Reintentando en {tiempo} segundos...")
                    time.sleep(tiempo)
                else:
                    raise


def preparar_post_como_historia(post_path, fondo_color=(0, 0, 0)):
    """
    Crea una imagen 9:16 con el post en el centro para simular compartir en historias
    """
    historia_w, historia_h = 1080, 1920
    post = Image.open(post_path).convert("RGBA")

    # Escalar post a un ancho maximo
    max_ancho = 900
    ratio = max_ancho / post.width
    nuevo_size = (int(post.width * ratio), int(post.height * ratio))
    post = post.resize(nuevo_size, Image.LANCZOS)

    # Crear fondo
    fondo = Image.new("RGB", (historia_w, historia_h), fondo_color)

    # Pegar post en el centro
    offset_x = (historia_w - post.width) // 2
    offset_y = (historia_h - post.height) // 2
    fondo.paste(post, (offset_x, offset_y), post)

    historia_path = os.path.join(config.OUTPUT_DIR, "historia.png")
    fondo.save(historia_path, "PNG")
    return historia_path


def subir_a_instagram():
    utils.log("Preparando publicacion...")
    ultima_fila = utils.obtener_ultima_fila_excel(config.EXCEL_FILE)

    if ultima_fila is None or ultima_fila.empty:
        utils.log("No hay frases disponibles")
        return

    imagen_path = os.path.join(config.OUTPUT_DIR, "resultado.png")
    if not os.path.exists(imagen_path):
        utils.log(f"Imagen no encontrada: {imagen_path}")
        return

    try:
        manager = InstagramManager()
        if not manager.login():
            raise Exception("No se pudo iniciar sesion en Instagram")

        caption = config.HASHTAGS

        # --- Publicar en feed (una sola vez, sin retry)
        utils.log(f"Subiendo imagen con hashtags: {caption}")
        media = manager.client.photo_upload(imagen_path, caption=caption)
        utils.log("Publicacion en feed exitosa")

        # --- Compartir en historia (con retry independiente)
        if config.SUBIR_A_HISTORIA == 1:
            try:
                utils.log("Preparando imagen para historia...")
                historia_path = preparar_post_como_historia(imagen_path)

                utils.log("Compartiendo publicacion en historia...")
                post_url = f"https://www.instagram.com/p/{media.code}/"
                link_sticker = StoryLink(webUri=post_url)

                manager.retry_upload(
                    manager.client.photo_upload_to_story,
                    path=historia_path,
                    links=[link_sticker]
                )
                utils.log("Historia compartida exitosamente")
            except Exception as e:
                utils.log(f"Error al subir historia: {str(e)}")

    except Exception as e:
        utils.log(f"Error al publicar: {str(e)}")


def main():
    subir_a_instagram()


if __name__ == "__main__":
    main()
