# IA Local ComfyUI API

Este repositorio contiene la API local que conecta un sistema web con ComfyUI para generar imágenes anatómicas mediante IA local.

La generación de imágenes se realiza en una computadora local con ComfyUI, mientras que el sistema web puede estar desplegado en Render u otro hosting.

---

## 1. Arquitectura general

```txt
Sistema web en Render / Hosting
        |
        | Solicita una imagen anatómica
        v
URL pública de Cloudflared
        |
        v
API local: local_image_server.py
        |
        v
ComfyUI local
        |
        v
Modelo IA instalado en la PC
```

---

## 2. Qué contiene este repositorio

```txt
ia-local-comfyui-api/
│
├── local_image_server.py
├── pelvis_workflow_api.json
├── generated_api/
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

---

## 3. Qué NO se sube a GitHub

No se sube:

```txt
ComfyUI/
venv_api/
venv/
models/
output/
input/
temp/
user/
*.safetensors
*.ckpt
*.pth
*.pt
*.onnx
*.gguf
*.bin
*.png
*.jpg
*.jpeg
*.webp
```

Motivo:

* `ComfyUI/` se instala aparte en cada PC.
* Los modelos IA pesan mucho.
* Los entornos virtuales se crean de nuevo.
* Las imágenes generadas no deben subirse al repositorio.

---

## 4. Requisitos previos

Antes de instalar se necesita:

* Windows 10 o Windows 11
* Python 3.11
* Git
* GPU NVIDIA recomendada
* ComfyUI instalado localmente
* Modelos IA descargados manualmente
* Cloudflared si se conectará con Render o un hosting externo

---

## 5. Paso 1: clonar este repositorio

En la nueva PC, abrir CMD, PowerShell o terminal de VS Code:

```cmd
cd C:\Users\TU_USUARIO\Desktop
git clone https://github.com/denilsaa/ia-local-comfyui-api.git
cd ia-local-comfyui-api
```

---

## 6. Paso 2: crear entorno virtual para la API local

```cmd
python -m venv venv_api
venv_api\Scripts\activate
pip install -r requirements.txt
```

Si todo sale bien, la API local ya tendrá sus librerías instaladas.

---

## 7. Paso 3: instalar ComfyUI

ComfyUI se instala aparte porque no se sube completo al repositorio.

Desde la carpeta donde quieres instalarlo:

```cmd
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

La estructura debería quedar así:

```txt
IA local/
│
├── ia-local-comfyui-api/
│   ├── local_image_server.py
│   ├── pelvis_workflow_api.json
│   └── requirements.txt
│
└── ComfyUI/
    ├── main.py
    ├── models/
    ├── input/
    ├── output/
    └── custom_nodes/
```

También puede quedar todo dentro de una misma carpeta, por ejemplo:

```txt
IA local/
│
├── local_image_server.py
├── pelvis_workflow_api.json
├── ComfyUI/
└── venv_api/
```

Lo importante es que `local_image_server.py` pueda conectarse a ComfyUI en:

```txt
http://127.0.0.1:8188
```

---

## 8. Paso 4: descargar el modelo IA

Para que ComfyUI genere imágenes, se necesita al menos un modelo base.

### Modelo mínimo recomendado

Para una GPU de 12 GB de VRAM, como RTX 3080 Ti, se recomienda iniciar con un modelo SDXL.

Descargar un checkpoint SDXL en formato:

```txt
.safetensors
```

Ejemplo de tipo de modelo:

```txt
SDXL base / SDXL realistic / SDXL medical-anatomy style
```

El archivo descargado debe colocarse en:

```txt
ComfyUI\models\checkpoints
```

Ejemplo:

```txt
ComfyUI\models\checkpoints\sdxl_model.safetensors
```

---

## 9. Modelos opcionales según el workflow

Dependiendo del workflow, también puede necesitar:

### VAE

Ruta:

```txt
ComfyUI\models\vae
```

### LoRA

Ruta:

```txt
ComfyUI\models\loras
```

### ControlNet

Ruta:

```txt
ComfyUI\models\controlnet
```

### Upscale model

Ruta:

```txt
ComfyUI\models\upscale_models
```

---

## 10. Cómo saber qué modelo necesita el workflow

Abrir ComfyUI:

```txt
http://127.0.0.1:8188
```

Luego cargar el archivo:

```txt
pelvis_workflow_api.json
```

Revisar los nodos como:

```txt
Load Checkpoint
Load VAE
Load LoRA
ControlNet Loader
Upscale Model Loader
```

El nombre del modelo que aparece en esos nodos debe existir en las carpetas correspondientes.

Si el workflow dice:

```txt
modelo_anatomia.safetensors
```

entonces ese archivo debe estar en:

```txt
ComfyUI\models\checkpoints\modelo_anatomia.safetensors
```

---

## 11. Paso 5: iniciar ComfyUI

Abrir una terminal:

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local\ComfyUI"
venv\Scripts\activate
python main.py
```

Si funciona, aparecerá algo parecido a:

```txt
To see the GUI go to: http://127.0.0.1:8188
```

Abrir en el navegador:

```txt
http://127.0.0.1:8188
```

---

## 12. Paso 6: iniciar la API local

Abrir otra terminal:

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local"
venv_api\Scripts\activate
python local_image_server.py
```

La API debe iniciar en:

```txt
http://127.0.0.1:8090
```

Si funciona, aparecerá algo parecido a:

```txt
Uvicorn running on http://127.0.0.1:8090
```

---

## 13. Orden correcto para iniciar todo en local

Siempre iniciar en este orden:

### Terminal 1: ComfyUI

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local\ComfyUI"
venv\Scripts\activate
python main.py
```

Esperar a que esté activo:

```txt
http://127.0.0.1:8188
```

### Terminal 2: API local

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local"
venv_api\Scripts\activate
python local_image_server.py
```

Esperar a que esté activo:

```txt
http://127.0.0.1:8090
```

---

## 14. Probar localmente

Abrir ComfyUI:

```txt
http://127.0.0.1:8188
```

Abrir la API local:

```txt
http://127.0.0.1:8090
```

Si la API usa FastAPI, también puede probarse:

```txt
http://127.0.0.1:8090/docs
```

---

## 15. Paso 7: instalar Cloudflared para usar con hosting

Cloudflared sirve para exponer la API local a internet y permitir que Render o un hosting se comuniquen con tu computadora.

Verificar si está instalado:

```cmd
cloudflared --version
```

Si no está instalado, descargar Cloudflared desde la página oficial de Cloudflare.

---

## 16. Paso 8: iniciar túnel público

Primero deben estar encendidos:

```txt
ComfyUI en http://127.0.0.1:8188
API local en http://127.0.0.1:8090
```

Luego abrir una tercera terminal:

```cmd
cloudflared tunnel --url http://127.0.0.1:8090
```

Cloudflared generará una URL pública temporal parecida a:

```txt
https://nombre-temporal.trycloudflare.com
```

Esa URL será el puente entre Render y tu API local.

---

## 17. Orden completo para usar con Render o hosting

### Terminal 1: iniciar ComfyUI

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local\ComfyUI"
venv\Scripts\activate
python main.py
```

### Terminal 2: iniciar API local

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local"
venv_api\Scripts\activate
python local_image_server.py
```

### Terminal 3: iniciar Cloudflared

```cmd
cloudflared tunnel --url http://127.0.0.1:8090
```

### Copiar la URL generada

Ejemplo:

```txt
https://nombre-temporal.trycloudflare.com
```

---

## 18. Configurar Render o hosting

En Render, entrar al servicio del sistema web y buscar:

```txt
Environment
Environment Variables
```

Agregar o actualizar una variable como:

```txt
LOCAL_IMAGE_SERVER_URL=https://nombre-temporal.trycloudflare.com
```

Dependiendo del código del sistema web, también podría llamarse:

```txt
IMAGE_API_URL
```

o:

```txt
LOCAL_LLM_IMAGE_URL
```

Después de cambiar la variable:

```txt
Manual Deploy
Redeploy latest commit
```

---

## 19. Importante sobre la URL del túnel

Si se usa:

```cmd
cloudflared tunnel --url http://127.0.0.1:8090
```

la URL es temporal.

Si cierras la terminal, apagas la PC o reinicias, la URL puede cambiar.

Cuando cambie la URL, se debe:

1. Iniciar ComfyUI.
2. Iniciar la API local.
3. Iniciar Cloudflared.
4. Copiar la nueva URL.
5. Poner la nueva URL en Render.
6. Hacer redeploy del sistema web.

---

## 20. Para un túnel fijo

Para uso más serio, se recomienda configurar un túnel fijo con Cloudflare Tunnel usando dominio propio.

Ventaja:

```txt
https://ia-local.tudominio.com
```

No cambia cada vez que se reinicia.

Desventaja:

```txt
Requiere cuenta Cloudflare y configuración adicional.
```

---

## 21. Comandos rápidos

### Iniciar ComfyUI

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local\ComfyUI"
venv\Scripts\activate
python main.py
```

### Iniciar API local

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local"
venv_api\Scripts\activate
python local_image_server.py
```

### Iniciar túnel

```cmd
cloudflared tunnel --url http://127.0.0.1:8090
```

---

## 22. Posibles errores

### Error: ComfyUI no abre

Revisar que esté activo:

```txt
http://127.0.0.1:8188
```

Si no abre, volver a ejecutar:

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local\ComfyUI"
venv\Scripts\activate
python main.py
```

---

### Error: la API local no responde

Revisar que esté activa:

```txt
http://127.0.0.1:8090
```

Si no responde:

```cmd
cd "C:\Users\TU_USUARIO\Desktop\IA local"
venv_api\Scripts\activate
python local_image_server.py
```

---

### Error: Render no genera imágenes

Revisar:

1. ComfyUI está encendido.
2. API local está encendida.
3. Cloudflared está encendido.
4. La URL pública del túnel está actualizada en Render.
5. Se hizo redeploy después de cambiar la variable.
6. El modelo existe en la carpeta correcta de ComfyUI.

---

### Error: ComfyUI no encuentra el modelo

Revisar el nombre del modelo en el workflow:

```txt
Load Checkpoint
```

Ese mismo modelo debe existir en:

```txt
ComfyUI\models\checkpoints
```

---

### Error: falta VAE, LoRA o ControlNet

Revisar los nodos del workflow y colocar los archivos en:

```txt
ComfyUI\models\vae
ComfyUI\models\loras
ComfyUI\models\controlnet
```

---

## 23. Resumen final

Para usar el LLM local con el sistema web:

```txt
1. Clonar repositorio
2. Crear venv_api
3. Instalar requirements.txt
4. Instalar ComfyUI aparte
5. Descargar modelo IA
6. Colocar modelo en ComfyUI\models\checkpoints
7. Iniciar ComfyUI en puerto 8188
8. Iniciar API local en puerto 8090
9. Iniciar Cloudflared
10. Copiar URL pública en Render
11. Hacer redeploy del sistema web
12. Probar generación de imágenes
```

Flujo final:

```txt
Render / Hosting
      ↓
Cloudflared Tunnel
      ↓
API local en puerto 8090
      ↓
ComfyUI en puerto 8188
      ↓
Modelo IA local
      ↓
Imagen anatómica generada
```
