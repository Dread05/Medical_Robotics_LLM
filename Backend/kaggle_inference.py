import time
import uuid
import threading
from typing import Union

import torch
import torch.nn.functional as F
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer

# Keep these IDs aligned with the existing MedRob AI backend.
CHAT_MODEL_ID = "qwen2.5-3b-instruct"
EMBEDDING_MODEL_ID = "text-embedding-nomic-embed-text-v1.5"

CHAT_MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"
EMBEDDING_MODEL_NAME = "nomic-ai/nomic-embed-text-v1.5"

CHAT_DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
EMBEDDING_DEVICE = (
    "cuda:1" if torch.cuda.is_available() and torch.cuda.device_count() > 1
    else CHAT_DEVICE
)

app = FastAPI(title="MedRob AI Model Server")
generation_lock = threading.Lock()

chat_tokenizer = None
chat_model = None
embedding_tokenizer = None
embedding_model = None


@app.on_event("startup")
def load_models():
    global chat_tokenizer, chat_model
    global embedding_tokenizer, embedding_model

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for this Kaggle model server.")

    print(f"Loading {CHAT_MODEL_NAME} on {CHAT_DEVICE}...", flush=True)
    chat_tokenizer = AutoTokenizer.from_pretrained(CHAT_MODEL_NAME)
    chat_model = AutoModelForCausalLM.from_pretrained(
        CHAT_MODEL_NAME,
        torch_dtype=torch.float16,
        low_cpu_mem_usage=True
    ).to(CHAT_DEVICE)
    chat_model.eval()

    print(f"Loading {EMBEDDING_MODEL_NAME} on {EMBEDDING_DEVICE}...", flush=True)
    embedding_tokenizer = AutoTokenizer.from_pretrained(
        EMBEDDING_MODEL_NAME,
        trust_remote_code=True
    )
    embedding_model = AutoModel.from_pretrained(
        EMBEDDING_MODEL_NAME,
        trust_remote_code=True,
        torch_dtype=torch.float16,
        low_cpu_mem_usage=True
    ).to(EMBEDDING_DEVICE)
    embedding_model.eval()

    print("Both models loaded successfully.", flush=True)
    print(f"Chat GPU: {CHAT_DEVICE}; embedding GPU: {EMBEDDING_DEVICE}", flush=True)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = CHAT_MODEL_ID
    messages: list[ChatMessage]
    temperature: float = 0.2
    max_tokens: int = 512


class EmbeddingRequest(BaseModel):
    model: str = EMBEDDING_MODEL_ID
    input: Union[str, list[str]]


@app.get("/")
def root():
    return {"status": "online", "service": "MedRob AI model inference"}


@app.get("/health")
def health():
    return {
        "status": "healthy" if chat_model is not None and embedding_model is not None else "loading",
        "chat_model": chat_model is not None,
        "embedding_model": embedding_model is not None,
        "chat_device": CHAT_DEVICE,
        "embedding_device": EMBEDDING_DEVICE
    }


@app.get("/v1/models")
def list_models():
    return {
        "object": "list",
        "data": [
            {"id": CHAT_MODEL_ID, "object": "model", "created": 0, "owned_by": "local"},
            {"id": EMBEDDING_MODEL_ID, "object": "model", "created": 0, "owned_by": "local"}
        ]
    }


@app.post("/v1/chat/completions")
def chat_completions(request: ChatCompletionRequest):
    if chat_model is None or chat_tokenizer is None:
        raise HTTPException(status_code=503, detail="Chat model is still loading.")

    try:
        messages = [{"role": m.role, "content": m.content} for m in request.messages]
        prompt = chat_tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )
        inputs = chat_tokenizer(prompt, return_tensors="pt").to(CHAT_DEVICE)

        with generation_lock, torch.inference_mode():
            output = chat_model.generate(
                **inputs,
                max_new_tokens=max(1, min(request.max_tokens, 1024)),
                do_sample=request.temperature > 0,
                temperature=max(request.temperature, 0.01),
                pad_token_id=chat_tokenizer.eos_token_id
            )

        new_tokens = output[0][inputs["input_ids"].shape[1]:]
        answer = chat_tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

        return {
            "id": f"chatcmpl-{uuid.uuid4().hex}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": CHAT_MODEL_ID,
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": answer},
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": int(inputs["input_ids"].shape[1]),
                "completion_tokens": int(new_tokens.shape[0]),
                "total_tokens": int(inputs["input_ids"].shape[1] + new_tokens.shape[0])
            }
        }
    except Exception as error:
        print("Chat inference error:", repr(error), flush=True)
        raise HTTPException(status_code=500, detail="Chat generation failed.")


def mean_pool(last_hidden_state, attention_mask):
    mask = attention_mask.unsqueeze(-1).expand(last_hidden_state.size()).float()
    summed = torch.sum(last_hidden_state * mask, dim=1)
    counts = torch.clamp(mask.sum(dim=1), min=1e-9)
    return summed / counts


@app.post("/v1/embeddings")
def create_embeddings(request: EmbeddingRequest):
    if embedding_model is None or embedding_tokenizer is None:
        raise HTTPException(status_code=503, detail="Embedding model is still loading.")

    texts = [request.input] if isinstance(request.input, str) else request.input
    if not texts:
        raise HTTPException(status_code=400, detail="Input cannot be empty.")

    try:
        # retrieval.py already supplies search_document: and search_query: prefixes.
        encoded = embedding_tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        ).to(EMBEDDING_DEVICE)

        with torch.inference_mode():
            output = embedding_model(**encoded)
            vectors = mean_pool(output.last_hidden_state, encoded["attention_mask"])
            vectors = F.normalize(vectors, p=2, dim=1)

        vectors = vectors.float().cpu().tolist()
        return {
            "object": "list",
            "data": [
                {"object": "embedding", "index": index, "embedding": vector}
                for index, vector in enumerate(vectors)
            ],
            "model": EMBEDDING_MODEL_ID,
            "usage": {"prompt_tokens": 0, "total_tokens": 0}
        }
    except Exception as error:
        print("Embedding inference error:", repr(error), flush=True)
        raise HTTPException(status_code=500, detail="Embedding generation failed.")
