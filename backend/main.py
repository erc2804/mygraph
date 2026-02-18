from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from config import EXTRACT_MODEL_LARGE, MAX_TOKENS_LARGE, CORS_ORIGINS
from extract.service import extract_and_store
from query.service import query_graph
from upload.service import extract_text_from_file

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExtractRequest(BaseModel):
    text: str


class QueryRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/extract")
def extract(req: ExtractRequest):
    try:
        graph = extract_and_store(req.text)
        return graph
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        text = await extract_text_from_file(file)
        graph = extract_and_store(
            text, model=EXTRACT_MODEL_LARGE, max_tokens=MAX_TOKENS_LARGE
        )
        return graph
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query")
def query(req: QueryRequest):
    try:
        answer = query_graph(req.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
