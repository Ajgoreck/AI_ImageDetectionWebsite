"""
cd API
fastapi run .\main.py --port 8001 --host 127.0.0.1
"""

import re
import os
import uuid
import base64
import shutil
import subprocess

import numpy
import httpx

import imageio.v2 as imageio
from fastapi import FastAPI, UploadFile


app = FastAPI()


def run_shell(command: str):
    return subprocess.call(command.split())


@app.post("/detect")
async def root(image: UploadFile):
    print("1")
    try:
        image_bytes = await image.read()
        image_matrix = imageio.imread(image_bytes)
    except ValueError as e:
        return {"message": "Not an image"}
    id = uuid.uuid4()

    os.mkdir(f"./temp/{str(id)}")
    imageio.imsave(f"./temp/{str(id)}/{str(id) + '.png'}", image_matrix)

    image_path = f"./temp/{str(id)}/{str(id)}.png"
    with open(image_path, "rb") as f:
        image_b64 = base64.b64encode(f.read()).decode()

    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post("http://localhost:11434/api/generate", json={
            "model": "qwen3-vl:4b",
            "prompt": "Is image AI generated? Say real or fake, and explain your answer in not more than 40 words.",
            "images": [image_b64],
            "stream": False,
        })
    response = resp.json()

    print("2")
    raw_description = response["response"]
    raw_description = re.sub(r"<think>.*?</think>", "", raw_description, flags=re.DOTALL)
    description = raw_description.strip()
    path = f"./temp/{str(id)}"
    run_shell(f"docker run --runtime=nvidia --gpus all -v {path}:/data -v {path}1:/data_out trufor -gpu 0 -in data/ -out data_out/")

    try:
        with numpy.load(f"{path}1/{id}.png.npz") as data:
            mask = [[float(i) for i in row] for row in data["map"]]
            score = float(data["score"])
    except Exception as e:
        data = {"score": 0.1, "conf": [0, 1, 2]}
        mask = [[float(i) for i in row] for row in data["map"]]
        score = float(data["score"])

    shutil.rmtree(f"./temp/{str(id)}")
    shutil.rmtree(f"./temp/{str(id)}1")

    return {"mask": mask,
            "score": score,
            "description": description}
