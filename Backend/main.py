import os
import secrets

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from retrieval import client
from agent import run_agent


app = FastAPI(
    title="MedRob AI API",
    description="Educational AI assistant for robotics, medical knowledge and medical robotics.",
    version="1.1.0"
)

# Public frontend access. API-key authentication is handled separately
# for the resource-intensive endpoints.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
)


def verify_api_key(x_api_key: str | None = Header(default=None)):
    expected_key = os.getenv("MEDROB_API_KEY")

    # Fail closed: never leave /chat or /models unprotected if the
    # environment variable was not configured.
    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="API authentication is not configured."
        )

    if not x_api_key or not secrets.compare_digest(x_api_key, expected_key):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key."
        )


class ChatRequest(BaseModel):
    message: str
    history: list[dict[str, str]] = Field(default_factory=list)


@app.get("/")
def home():
    return {"status": "online", "application": "MedRob AI"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/models", dependencies=[Depends(verify_api_key)])
def get_models():
    try:
        response = client.models.list()
        models = []

        for model in response.data:
            model_id = model.id
            role = "Embedding Model" if "embedding" in model_id.lower() else "Language Model"
            models.append({
                "id": model_id,
                "role": role,
                "status": "Available"
            })

        return {"success": True, "models": models}

    except Exception as error:
        print("Model listing error:", repr(error))
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve models from the model server."
        )


@app.post("/chat", dependencies=[Depends(verify_api_key)])
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        history = [
            item for item in request.history
            if item.get("role") in ["user", "assistant"]
            and isinstance(item.get("content"), str)
        ]

        result = run_agent(message, history=history)
        return {
            "success": result.get("success", True),
            "answer": result.get("answer", "I couldn't generate a response.")
        }

    except Exception as error:
        print("Chat API error:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message."
        )
