# app_forward.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "LLM-Model2"   # replace with your model name

app = FastAPI()

class GenRequest(BaseModel):
    prompt: str
    stream: bool = False
    options: dict | None = None


@app.get("/")
def read_root():
    return {"Hello": "World"}



@app.post("/generate")
def generate(req: GenRequest):
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": req.prompt,
        "stream": req.stream,
    }
    if req.options:
        payload["options"] = req.options

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=60)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=str(e))

    full_response = resp.json().get("response", "")

    # Define all possible end markers
    end_markers = ["<user>", "<END>", "<end>", "<|user|>"]

    # Find the earliest occurrence of any end marker
    min_index = len(full_response)
    for marker in end_markers:
        idx = full_response.find(marker)
        if idx != -1 and idx < min_index:
            min_index = idx

    # Slice the response up to the first end marker
    clean_response = full_response[:min_index].strip() if full_response else ""

    return {"response": clean_response}

