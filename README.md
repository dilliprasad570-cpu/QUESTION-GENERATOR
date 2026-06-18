# Question Generator

## What This Project Does

A simple web app that takes any text (notes, articles, chapters) and generates questions from it using an AI model. You pick the question type — MCQs, Short Answer, or Interview — and the AI generates relevant questions.

---

## Architecture (How It Works)

```
User (Browser)
     │
     ▼
┌──────────────┐
│  Gradio UI   │  ← Web interface (runs on localhost:7860)
│  (app.py)    │
└──────┬───────┘
       │  User pastes text + picks question type
       ▼
┌──────────────────┐
│  OpenAI SDK      │  ← We use the OpenAI Python library, but point it
│  (as API client) │     to NVIDIA's server instead of OpenAI's server
└──────┬───────────┘
       │  Sends the text + system prompt to the AI model
       ▼
┌──────────────────────────────────┐
│  NVIDIA NIM API                  │  ← Cloud endpoint that hosts the LLM
│  (integrate.api.nvidia.com/v1)   │
│  Model: openai/gpt-oss-120b     │
└──────────────────────────────────┘
       │
       ▼
  AI-generated questions returned to the browser
```

---

## How I Built It (Step by Step)

### Step 1: Set Up the Environment
- Created a project folder `QUESTION GENERATOR`
- Created a `.env` file to store the NVIDIA API key securely (so it's not hardcoded in the source code)
- Used `python-dotenv` to load the key from `.env` at runtime

### Step 2: Connected to the AI Model
- Used the **OpenAI Python SDK** (`from openai import OpenAI`)
- The trick: NVIDIA's API uses the **same format** as OpenAI's API, so we just changed the `base_url` to point to NVIDIA instead:
  ```python
  client = OpenAI(
      base_url="https://integrate.api.nvidia.com/v1",
      api_key=os.getenv("NVIDIA_GPT_API_KEY")
  )
  ```
- This means we get to use the familiar OpenAI SDK but run inference on NVIDIA's hosted model

### Step 3: Defined the Question Types
- Created a dictionary mapping each question type to a **system prompt** that tells the AI what kind of questions to generate:
  - `"MCQs"` → generate multiple-choice questions
  - `"Short Answer"` → generate short-answer questions
  - `"Interview"` → generate interview-style questions

### Step 4: Wrote the Core Function
- `question_generator(content, persona)` — this is the brain of the app
- It takes the user's pasted text and the selected question type
- Calls `client.responses.create()` with:
  - `instructions` = the system prompt (from the dictionary)
  - `input` = the user's pasted content
  - `temperature=0.7` (balances creativity vs precision)
  - `max_output_tokens=500` (keeps responses concise)
- Returns `response.output_text` back to the UI

### Step 5: Built the Web UI with Gradio
- Used `gr.Interface()` — Gradio auto-generates a clean web page from just a Python function
- **Inputs:**
  - A `Textbox` for pasting study material
  - A `Radio` selector for picking the question type (MCQs / Short Answer / Interview)
- **Output:**
  - A `Textbox` that displays the generated questions
- No HTML, CSS, or JavaScript needed — Gradio handles it all

### Step 6: Launch
- `demo.launch(debug=True)` starts a local web server on `http://127.0.0.1:7860`
- Open that URL in the browser and the app is ready to use

---

## Project Files

```
QUESTION GENERATOR/
├── app.py        ← All the application logic (single file)
├── .env          ← Stores the API key (NVIDIA_GPT_API_KEY=nvapi-...)
└── README.md     ← This file
```

---

## Key Decisions & Why

| Decision | Why |
|---|---|
| OpenAI SDK for NVIDIA | NVIDIA uses the same API format as OpenAI, so we reuse the SDK by just changing `base_url` |
| Gradio for UI | Zero frontend code needed — one Python function becomes a full web app |
| `.env` for secrets | Keeps API keys out of source code (important for sharing/GitHub) |
| `responses.create` | Uses the newer OpenAI Responses API format with `instructions` + `input` |

---

## How to Run

```bash
pip install gradio openai python-dotenv
python app.py
# Open http://127.0.0.1:7860 in your browser
```
