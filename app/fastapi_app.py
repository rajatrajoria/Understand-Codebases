# app/fastapi_app.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import shutil
import os
import uuid
import zipfile
from app.config import settings 


from scripts.ingest_codebase import ingest_codebase
from app.llm.generation import generate_answer

app = FastAPI(title="Codebase Understanding Agent")

UPLOAD_DIR = "uploaded_codebases"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Keep track of last ingested codebase path
last_ingested_path = None

# ----------------------------
# Pydantic model for /chat
# ----------------------------
class QuestionPayload(BaseModel):
    question: str

# ----------------------------
# Endpoint: Upload codebase ZIP
# ----------------------------
@app.post("/upload")
async def upload_codebase(zip_file: UploadFile = File(...)):
    global last_ingested_path
    zip_file.filename = "project.zip"
    folder_name = os.path.splitext(zip_file.filename)[0]
    extract_path = os.path.join(UPLOAD_DIR, folder_name)
    project_folder = os.path.join(UPLOAD_DIR, os.path.splitext(zip_file.filename)[0])


    # If folder exists, remove it
    if os.path.exists(extract_path):
        shutil.rmtree(extract_path)

    os.makedirs(extract_path, exist_ok=True)

    
    zip_path = os.path.join(extract_path, zip_file.filename)
    with open(zip_path, "wb") as buffer:
        shutil.copyfileobj(zip_file.file, buffer)

    # Extract ZIP to same folder
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)

    # Remove the ZIP file after extraction
    os.remove(zip_path)

    last_ingested_path = extract_path

    settings.set_codebase_path(extract_path)

    # Call your ingestion function, make sure it uses last_ingested_path dynamically
    ingest_codebase()

    return JSONResponse({
        "message": "Codebase uploaded and ingested successfully.",
        "path": project_folder
    })

# ----------------------------
# Endpoint: Ask question
# ----------------------------
@app.post("/chat")
async def ask_question(payload: QuestionPayload):
    answer = generate_answer(payload.question)
    return JSONResponse({
        "question": payload.question,
        "answer": answer
    })
