# IA Local ComfyUI API

Este proyecto ejecuta una API local para conectar el sistema web con ComfyUI y generar imágenes anatómicas.

## Requisitos

- Python 3.11
- Git
- ComfyUI instalado aparte
- Modelos IA descargados manualmente

## Ejecutar API local

```cmd
cd "C:\Users\denil\Desktop\IA local"
venv_api\Scripts\activate
python local_image_server.py

La API se ejecuta en:

http://127.0.0.1:8090

Ejecutar ComfyUI
cd "C:\Users\denil\Desktop\IA local\ComfyUI"
venv\Scripts\activate
python main.py

ComfyUI se ejecuta en:

http://127.0.0.1:8188