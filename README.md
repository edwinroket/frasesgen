# FrasesGen - Bot de publicaciones en Instagram

FrasesGen es un bot automatico que genera frases con IA (Gemini), las convierte en imagen y las publica en Instagram en horarios aleatorios.

---

## 🚀 Funcionalidades

- Genera frases usando Google Gemini API.
- Guarda frases en Google Sheets o Excel local.
- Renderiza la frase en una imagen PNG.
- Publica en el feed de Instagram.
- Opcional: comparte en historias.
- Horarios de publicacion aleatorios entre un rango (ej: 08:00 - 23:00).

---

## 📂 Estructura del proyecto

```bash
frasesgen/
│── assets/             # Recursos (plantillas, fuentes)
│── output/             # Imagenes generadas
│── secrets/            # Credenciales privadas (IGNORADO en git)
│── src/
│   ├── config.py       # Configuracion (usa variables de entorno)
│   ├── main.py         # Orquestador principal
│   ├── poster.py       # Publicacion en Instagram
│   ├── utils.py        # Funciones auxiliares
│   ├── utils_gsheet.py # Conexion con Google Sheets
│   ├── generar_frase.py# Generacion de frases
│   ├── render_frase.py # Renderizado de imagen
│── requirements.txt    # Dependencias
│── .gitignore
│── README.md


🔑 Configuracion

Este proyecto necesita varias credenciales:

*Google Gemini API*

Crear un proyecto en Google AI Studio. https://aistudio.google.com/app/apikey 

Guardar la API_KEY y ponerla en .env.

*Google Sheets API*

Crear un proyecto en Google Cloud Console. https://console.cloud.google.com/ 

Activar API de Google Sheets y Drive.

Crear credenciales de Service Account y descargar JSON.

Guardar en secrets/google_credentials.json.

Compartir tu hoja de calculo con el email del servicio.

*Instagram*

Crear una cuenta secundaria (no tu cuenta principal).

Definir IG_USERNAME y IG_PASSWORD en .env.
⚠️ Importante: el uso de bots va en contra de las politicas de Instagram. Hazlo bajo tu propio riesgo.

▶️ Ejecucion

Crear entorno virtual:

python3 -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows


Instalar dependencias:

pip install -r requirements.txt


Ejecutar el bot:

python src/main.py