
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from retrieval import client
from agent import run_agent

app = FastAPI(
    title="MedRob AI API",
    description="Educational AI assistant for robotics, medical knowledge and medical robotics.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: list[dict[str, str]] = Field(default_factory=list)


@app.get("/")
def home():
    return {
        "status": "online",
        "application": "MedRob AI"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/models")
def get_models():
    try:
        response = client.models.list()

        models = []

        for model in response.data:
            model_id = model.id

            if "embedding" in model_id.lower():
                role = "Embedding Model"
            else:
                role = "Language Model"

            models.append({
                "id": model_id,
                "role": role,
                "status": "Available"
            })

        return {
            "success": True,
            "models": models
        }

    except Exception as error:
        print("Model listing error:", error)
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve models from Bionic."
        )

@app.post("/chat")
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        # Keep only valid previous conversation messages.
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
        print("Chat API error:", error)

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message."
        )
