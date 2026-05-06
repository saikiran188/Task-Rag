from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from processor import ConversationProcessor
from rag_engine import RAGEngine
from fastapi.middleware.cors import CORSMiddleware
import os
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
# Note: In a real app, you might want to process once and then load the DB
processor = ConversationProcessor()
rag = RAGEngine()

class QueryRequest(BaseModel):
    query: str

@app.post("/query")
async def query_chatbot(request: QueryRequest):
    try:
        answer = rag.query(request.query)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/persona")
async def get_persona():
    try:
        # Load from file if exists
        if os.path.exists("persona.json"):
            with open("persona.json", "r") as f:
                return json.load(f)
        persona = processor.extract_persona()
        return persona
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process")
async def process_data(csv_path: str = "conversations.csv"):
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="CSV file not found")
    try:
        processor.process_conversations(csv_path)
        return {"message": "Data processed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
