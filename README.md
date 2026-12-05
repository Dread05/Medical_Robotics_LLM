# MedRob AI

MedRob AI is a local, educational AI assistant focused on **Robotics, Medical Knowledge, and Medical Robotics**. It combines a Next.js web interface, a Python FastAPI backend, a small locally hosted language model, and a retrieval-based knowledge base.

The project is an educational prototype. It is **not clinically validated** and must not be used for diagnosis, treatment decisions, surgical guidance, or controlling physical robots.

---

## Features

- Chat-style web interface built with Next.js.
- Local language-model inference through an OpenAI-compatible API endpoint.
- Agent workflow that identifies the topic, selects supported domains, retrieves relevant knowledge, and generates an answer.
- Retrieval-Augmented Generation (RAG) using a small local knowledge base.
- Conversation history passed to the backend for follow-up questions.
- Model page that displays models available from the local inference server.
- Animated thinking indicator while a response is being generated.
- Browser-side conversation history saved in local storage.

## Supported subject areas

### Robotics
- Robots and types of robots
- Robot components, sensors, actuators, and motors
- Robot arms and manipulators
- Forward and inverse kinematics
- Degrees of freedom
- Motion planning, navigation, and automation
- Robotics control systems

### Medical knowledge
- Basic medical terminology
- Anatomy
- Surgical instruments
- Medical equipment
- Basic surgical concepts

### Medical robotics
- Surgical robots and robotic surgery
- Medical robot systems
- Robotic surgical instruments
- Surgical navigation
- Haptic feedback
- Teleoperation

The current local knowledge base contains **30 entries**:
- 20 medical knowledge entries
- 5 robotics entries
- 5 medical robotics entries

The assistant can explain basic, established concepts when the local knowledge base does not contain a matching entry. It should be transparent when information is unavailable.

---

## Technology stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Icons | lucide-react |
| Backend API | Python, FastAPI, Uvicorn |
| Model API client | OpenAI Python SDK |
| Language model | Qwen2.5-3B-Instruct |
| Embedding model | nomic-embed-text-v1.5 |
| Inference server | A local server exposing an OpenAI-compatible API |
| Knowledge storage | Local JSON knowledge files |

### Versions used during development

The following versions are confirmed from the development environment:

| Software | Version |
|---|---|
| Node.js | `v26.14.0` |
| npm | `11.21.3` |
| Python | Use Python 3.10 or newer; the exact development version was not recorded |
| Next.js / React / Tailwind CSS | Use the versions pinned in `frontend/package-lock.json` |

To see the exact frontend dependency versions in your checkout:

```powershell
cd frontend
npm list next react react-dom tailwindcss
```

Keep `package-lock.json` in the repository. It records the exact npm dependency versions used by the project.

---

## AI models

The local inference server must provide both models below. Model identifiers are the names used by the application.

| Purpose | Model identifier | Model details |
|---|---|---|
| Chat and response generation | `qwen2.5-3b-instruct` | Qwen2.5 Instruct, approximately 3 billion parameters |
| Text embeddings and knowledge retrieval | `text-embedding-nomic-embed-text-v1.5` | Nomic Embed Text v1.5, 768-dimensional embeddings |

### 1. Qwen2.5-3B-Instruct

This model is used for:
- Classifying requests when deterministic keyword detection is insufficient.
- Planning the agent's response workflow.
- Generating educational answers using the retrieved knowledge and conversation history.

**Practical hardware guidance**

- A 3B-parameter model is intended to be relatively lightweight compared with larger language models.
- A quantized build, such as a 4-bit quantization, is recommended for a computer with limited GPU memory.
- Around 4 GB of dedicated VRAM may require partial CPU offloading, depending on the model file, context length, inference-server settings, and available memory.
- 16 GB or more of system RAM is a practical starting point. More memory can help when some model layers are offloaded to the CPU.
- Actual speed and memory use depend on the quantization and inference server.

### 2. Nomic Embed Text v1.5

This model converts text into numerical embeddings. MedRob AI uses those embeddings to compare a user's question with the entries in the local knowledge base.

- Embedding size used by the project: **768 dimensions**.
- The embedding model must be available from the same local inference server.
- Use the same embedding model when indexing the knowledge base and when searching it. Changing embedding models requires rebuilding the stored knowledge embeddings.

> The model identifiers above must match the identifiers expected by the backend and returned by the local server. If your inference application displays a different model ID, update the corresponding constants in the backend configuration.

---

## Requirements

### Hardware

Recommended practical development setup:

- Windows 10/11, Linux, or macOS.
- 16 GB RAM or more.
- A modern multi-core CPU.
- Dedicated GPU optional; 4 GB VRAM can be restrictive and may require CPU offloading.
- Enough free disk space for the model files, Python environment, Node dependencies, and project files.

The project can run without a dedicated GPU if the inference server supports CPU inference, but response generation may be slower.

### Software

Install:

1. **Python 3.10 or newer**
2. **Node.js and npm**
3. **Git**
4. A local model/inference application that can load the two models and expose an OpenAI-compatible API
5. **Visual Studio Code** (optional, recommended for development)

The backend is configured to connect to:

```text
http://localhost:1235/v1
```

If your local inference server uses another address or port, update the `base_url` in the backend model connection and make sure the model-list endpoint uses the same server.

---

## Project structure

The relevant project layout is:

```text
Medical_Robotics_LLM/
│
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── retrieval.py
│   └── knowledge/
│       ├── medical.json
│       ├── robotics.json
│       └── medical_robotics.json
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── layout.tsx
│   │   └── globals.css
│   ├── package.json
│   └── package-lock.json
│
├── .venv/
└── README.md
```

Your local checkout may contain additional configuration or support files. Do not commit `.venv`, `node_modules`, model weights, API keys, or local environment files.

---

## Setup

### 1. Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Medical_Robotics_LLM
```

### 2. Create and activate the Python virtual environment

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can run the environment's Python executable directly instead:

```powershell
.\.venv\Scripts\python.exe --version
```

### 3. Install backend dependencies

If the repository contains `backend/requirements.txt`:

```powershell
pip install -r backend/requirements.txt
```

If it does not, install the packages used by the backend and verify any additional imports in `agent.py`, `retrieval.py`, and `main.py`:

```powershell
pip install fastapi uvicorn openai numpy
```

If you add or change dependencies, save the tested versions in `backend/requirements.txt` so another developer can reproduce the environment.

### 4. Install frontend dependencies

```powershell
cd frontend
npm install
cd ..
```

---

## Configure and start the local models

1. Open your local inference application.
2. Load `qwen2.5-3b-instruct`.
3. Load `text-embedding-nomic-embed-text-v1.5`.
4. Start its OpenAI-compatible API server on port `1235`, or update the backend configuration to match your server address.
5. Confirm that both model IDs are available.

In PowerShell, check the models endpoint:

```powershell
Invoke-RestMethod http://localhost:1235/v1/models
```

The response should include model IDs corresponding to:

```text
qwen2.5-3b-instruct
text-embedding-nomic-embed-text-v1.5
```

**Important:** Start the inference server and load both models before starting the backend. The retrieval module loads the knowledge base and creates/loads embeddings during backend initialization.

---

## Run the application

You need three running processes: the local inference server, the Python backend, and the Next.js frontend.

### Terminal 1: Start the local inference server

Start your local inference application, load both required models, and enable its API server at:

```text
http://localhost:1235/v1
```

Keep it running.

### Terminal 2: Start the FastAPI backend

From the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

If `main.py` is inside the `backend` directory, first change into that directory:

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The backend should start at:

```text
http://127.0.0.1:8000
```

Expected startup output includes a successful knowledge-base load and the number of loaded entries.

### Terminal 3: Start the Next.js frontend

Open another terminal:

```powershell
cd frontend
npm run dev
```

Open the application in your browser:

```text
http://localhost:3000
```

### Startup order

Always start the services in this order:

1. Local inference server and both models
2. FastAPI backend
3. Next.js frontend

If the backend starts before the inference server is ready, model or embedding initialization may fail.

---

## How the system works

A typical user request follows this workflow:

1. **User input:** The user submits a question in the Next.js chat interface.
2. **API request:** The frontend sends the message and recent conversation history to the FastAPI backend.
3. **Conversation handling:** Basic greetings, acknowledgements, and identity questions are handled directly.
4. **Domain detection:** The agent checks whether the question belongs to robotics, medical knowledge, or medical robotics.
5. **Planning:** The agent determines the supported domain and prepares the response workflow. Qwen is used as a fallback classifier when keyword detection does not identify a domain.
6. **Knowledge retrieval:** The retrieval module searches the local knowledge base for relevant information.
7. **Response generation:** Qwen generates an answer using the system instructions, retrieved information, and conversation history.
8. **Display:** The backend returns the answer and the frontend displays it in the chat.

This is a small agentic workflow with retrieval. It is not an autonomous surgical system and does not operate physical robots.

---

## API

The frontend communicates with the FastAPI backend.

### Chat

```http
POST /chat
```

The request contains the user's message and conversation history. The backend passes these to the agent and returns the generated answer.

Example request body:

```json
{
  "message": "What is a surgical robot?",
  "history": []
}
```

### Models

```http
GET /models
```

Returns the models exposed by the configured local inference server. The frontend uses this to populate the Models page.

### API documentation

When the backend is running, FastAPI's interactive API documentation is usually available at:

```text
http://127.0.0.1:8000/docs
```

---

## Adding knowledge

The local knowledge files are stored in:

```text
backend/knowledge/
```

The current knowledge base is split into:

- `medical.json`
- `robotics.json`
- `medical_robotics.json`

Add new entries using the same JSON structure as the existing entries. The current entries use fields such as:

- `name`
- `category`
- `function`
- `characteristics`
- `alternative_names`

Follow the exact structure already used in the relevant JSON file. After changing the knowledge files, restart the backend so the retrieval system can load the updated content and rebuild its embeddings if required.

---

## Limitations and safety

- MedRob AI is an educational prototype, not a clinically validated product.
- It does not diagnose diseases or recommend treatments.
- It must not be used to make clinical decisions.
- It cannot see, control, or authorize movements of physical surgical instruments or robots.
- The quality of retrieval depends on the coverage and accuracy of the local knowledge base.
- If the knowledge base has no relevant entry, the language model may provide a basic explanation from its general training. Such answers should be independently verified.
- Local inference performance depends on hardware, quantization, context length, and server configuration.
- The application is configured for local development. Public deployment requires a separately hosted backend and inference service; exposing a local model server directly to the public internet is not recommended.

---

## Troubleshooting

### The backend cannot connect to the model server

- Confirm the local inference application is running.
- Confirm both required models are loaded.
- Check `http://localhost:1235/v1/models`.
- Confirm the `base_url` in the backend matches the server address.

### The knowledge base fails to load

- Confirm the JSON files are present in `backend/knowledge/`.
- Check that each JSON file contains valid JSON.
- Start the backend from the correct directory.
- Check the terminal for the exact Python traceback.

### The frontend cannot reach the backend

- Confirm FastAPI is running on port `8000`.
- Confirm the frontend API URL points to `http://127.0.0.1:8000`.
- Check the backend CORS configuration allows `http://localhost:3000`.

### The Models page is empty

- Check that the local inference server is running.
- Open `http://localhost:1235/v1/models` and verify the model IDs.
- Check the backend's `/models` endpoint and the browser console for errors.

### PowerShell cannot activate the virtual environment

Use the virtual environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

---

## Before pushing to GitHub

Check that the repository does **not** contain:

- `.venv/`
- `frontend/node_modules/`
- Model weight files
- `.env` files or API keys
- Local caches or generated embedding files that should be recreated

A basic `.gitignore` should include:

```gitignore
# Python
.venv/
__pycache__/
*.py[cod]
.pytest_cache/

# Node / Next.js
node_modules/
.next/
out/
npm-debug.log*

# Environment and secrets
.env
.env.*
!.env.example

# Local model and generated data
*.gguf
*.safetensors
*.bin
models/
```

Keep `frontend/package-lock.json` and your backend dependency file in Git so the project can be installed reproducibly.

---

## License

Add the license you intend to use before publishing the repository. Do not claim a license unless you have chosen one.
