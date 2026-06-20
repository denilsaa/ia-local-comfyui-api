import json
import os
import time
import uuid
import threading
from pathlib import Path

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

COMFYUI_URL = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188")
BASE_DIR = Path(os.getenv("IA_LOCAL_BASE_DIR", r"C:\Users\denil\Desktop\IA local"))
WORKFLOW_PATH = Path(os.getenv("WORKFLOW_PATH", str(BASE_DIR / "pelvis_workflow_api.json")))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", str(BASE_DIR / "generated_api")))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Servidor local ComfyUI Async")

JOBS = {}


class ImageRequest(BaseModel):
    prompt: str
    negative_prompt: str = (
        "text, labels, letters, words, watermark, logo, blurry, low quality, "
        "distorted anatomy, deformed pelvis, extra bones, malformed bones, blood, "
        "gore, surgery, cartoon, messy composition, bad proportions"
    )
    width: int = 1024
    height: int = 1024


def load_workflow():
    if not WORKFLOW_PATH.exists():
        raise FileNotFoundError(f"No existe el workflow: {WORKFLOW_PATH}")
    with open(WORKFLOW_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def set_prompt_fields(workflow, prompt, negative_prompt, width, height):
    for node_id, node in workflow.items():
        class_type = node.get("class_type", "")
        inputs = node.get("inputs", {})

        if class_type == "CLIPTextEncode":
            current_text = str(inputs.get("text", "")).lower()
            if (
                "watermark" in current_text
                or "bad proportions" in current_text
                or "low quality" in current_text
            ):
                inputs["text"] = negative_prompt
            else:
                inputs["text"] = prompt

        if class_type == "EmptyLatentImage":
            inputs["width"] = int(width)
            inputs["height"] = int(height)
            inputs["batch_size"] = 1

        if class_type == "KSampler":
            inputs["steps"] = int(os.getenv("COMFY_STEPS", str(inputs.get("steps", 26))))
            inputs["cfg"] = float(os.getenv("COMFY_CFG", str(inputs.get("cfg", 7))))
            inputs["seed"] = int(time.time() * 1000) % 999999999999999

    return workflow


def queue_prompt(prompt_workflow):
    response = requests.post(f"{COMFYUI_URL}/prompt", json={"prompt": prompt_workflow}, timeout=20)
    response.raise_for_status()
    return response.json()


def get_history(prompt_id):
    response = requests.get(f"{COMFYUI_URL}/history/{prompt_id}", timeout=20)
    response.raise_for_status()
    return response.json()


def find_output_file(history_data):
    if not history_data:
        return None

    for _, run_data in history_data.items():
        outputs = run_data.get("outputs", {})
        for _, output in outputs.items():
            images = output.get("images", [])
            if images:
                return images[0]
    return None


def generate_job(job_id, data: ImageRequest):
    try:
        JOBS[job_id] = {
            "status": "running",
            "message": "Generando imagen en ComfyUI...",
            "filename": "",
            "local_path": "",
            "error": "",
        }

        workflow = load_workflow()
        workflow = set_prompt_fields(
            workflow,
            data.prompt,
            data.negative_prompt,
            data.width,
            data.height,
        )

        result = queue_prompt(workflow)
        prompt_id = result["prompt_id"]

        JOBS[job_id]["comfy_prompt_id"] = prompt_id

        for _ in range(300):
            time.sleep(2)
            history = get_history(prompt_id)
            image_info = find_output_file(history)

            if image_info:
                filename = image_info["filename"]
                subfolder = image_info.get("subfolder", "")
                img_url = f"{COMFYUI_URL}/view?filename={filename}&subfolder={subfolder}&type=output"

                img_response = requests.get(img_url, timeout=60)
                img_response.raise_for_status()

                out_name = f"{uuid.uuid4().hex}.png"
                out_path = OUTPUT_DIR / out_name
                with open(out_path, "wb") as f:
                    f.write(img_response.content)

                JOBS[job_id] = {
                    "status": "done",
                    "message": "Imagen generada correctamente.",
                    "filename": out_name,
                    "local_path": str(out_path),
                    "download_url": f"/image/{out_name}",
                    "error": "",
                }
                return

        JOBS[job_id] = {
            "status": "error",
            "message": "Tiempo de espera agotado al generar imagen.",
            "filename": "",
            "local_path": "",
            "error": "timeout",
        }

    except Exception as error:
        JOBS[job_id] = {
            "status": "error",
            "message": "Error al generar imagen.",
            "filename": "",
            "local_path": "",
            "error": str(error),
        }


@app.get("/")
def home():
    return {
        "status": "ok",
        "message": "Servidor local ComfyUI async activo",
        "comfyui_url": COMFYUI_URL,
    }


@app.post("/generate-anatomy")
def submit_anatomy(data: ImageRequest):
    job_id = uuid.uuid4().hex
    JOBS[job_id] = {
        "status": "queued",
        "message": "Trabajo recibido.",
        "filename": "",
        "local_path": "",
        "error": "",
    }

    thread = threading.Thread(target=generate_job, args=(job_id, data), daemon=True)
    thread.start()

    return {
        "ok": True,
        "job_id": job_id,
        "status": "queued",
        "check_url": f"/job/{job_id}",
    }


@app.get("/job/{job_id}")
def get_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job no encontrado")
    return {"ok": True, "job_id": job_id, **job}


@app.get("/image/{filename}")
def get_image(filename: str):
    safe_name = Path(filename).name
    path = OUTPUT_DIR / safe_name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Imagen no encontrada")

    from fastapi.responses import FileResponse
    return FileResponse(path, media_type="image/png", filename=safe_name)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8090)
