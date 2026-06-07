import os
import uuid
import imageio.v2 as imageio
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import requests
from fastapi.responses import JSONResponse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
UPLOAD_FOLDER = os.path.join(STATIC_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = FastAPI(debug=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "uploaded_images": None,
            "error": None
        }
    )


@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse(
        "about.html",
        {
            "request": request
        }
    )


@app.post("/detect", response_class=HTMLResponse)
async def detect(request: Request, images: list[UploadFile] = File(...)):
    if not images or len(images) == 0:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "uploaded_images": None,
                "error": "Please select at least one image."
            }
        )

    if len(images) > 10:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "uploaded_images": None,
                "error": "You can upload a maximum of 10 images at once."
            }
        )

    uploaded_images = []

    for image in images:
        try:
            image_bytes = await image.read()
            imageio.imread(image_bytes)
        except Exception:
            return templates.TemplateResponse(
                "index.html",
                {
                    "request": request,
                    "uploaded_images": None,
                    "error": f"File '{image.filename}' is not a valid image."
                }
            )

        original_name = image.filename if image.filename else "image"
        extension = os.path.splitext(original_name)[1].lower()

        if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
            return templates.TemplateResponse(
                "index.html",
                {
                    "request": request,
                    "uploaded_images": None,
                    "error": f"File '{original_name}' has unsupported format."
                }
            )

        unique_name = f"{uuid.uuid4().hex}{extension}"
        save_path = os.path.join(UPLOAD_FOLDER, unique_name)

        with open(save_path, "wb") as f:
            f.write(image_bytes)

        files = {'image': (unique_name, image_bytes)}

        response = requests.post(
            'http://127.0.0.1:8001/detect',
            files=files,
        )

        'http://127.0.0.1:8001/description',
        'http://127.0.0.1:8001/model1',
        'http://127.0.0.1:8001/model2',

        data = response.json()
        mask = data["mask"]
        print(data["description"])
        result = {
            "description": data["description"],
            "mask": mask,
            "score": round(data["score"] * 100)
        }

        uploaded_images.append({
            "filename": original_name,
            "url": "/static/uploads/" + unique_name,
            "result": result
        })

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "uploaded_images": uploaded_images,
            "error": None
        }
    )


@app.post("/detect/single")
async def detect_single(image: UploadFile = File(...)):
    try:
        image_bytes = await image.read()
        imageio.imread(image_bytes)
    except Exception:
        return JSONResponse({"error": f"'{image.filename}' is not a valid image."}, status_code=400)

    original_name = image.filename or "image"
    extension = os.path.splitext(original_name)[1].lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
        return JSONResponse({"error": f"'{original_name}' has unsupported format."}, status_code=400)

    unique_name = f"{uuid.uuid4().hex}{extension}"
    save_path = os.path.join(UPLOAD_FOLDER, unique_name)

    with open(save_path, "wb") as f:
        f.write(image_bytes)

    response = requests.post(
        "http://127.0.0.1:8001/detect",
        files={"image": (unique_name, image_bytes)},
    )

    data = response.json()
    return {
        "url": "/static/uploads/" + unique_name,
        "mask": data["mask"],
        "score": data["description"].split(".")[0],
        "description": data["description"]
    }