# House Listings Finder

An AI-powered **House Listings Finder** built with **Streamlit**, **FastAPI**, **Pydantic**, and the **Gemini API** (via the OpenAI-compatible SDK). Users enter natural-language property preferences or selling details and receive **1–2 structured, realistic property listings** rendered as cards in the UI or returned as validated JSON from the REST API.

---

## Tech Stack

| Layer | Technology | Role in Project |
| :--- | :--- | :--- |
| **Web Frontend** | [Streamlit](https://streamlit.io/) | Interactive form, sidebar key input, and side-by-side listing cards (`ui.py`) |
| **REST API** | [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) | HTTP endpoints (`GET /`, `POST /listings`, `POST /analyze`) and Swagger `/docs` (`api.py`) |
| **Schema Validation** | [Pydantic](https://docs.pydantic.dev/) | Enforces strict output structure (`Result`, `HouseListing`) (`schema.py`) |
| **LLM Integration** | `openai` SDK -> **Gemini API** (`gemini-3.5-flash-lite`) | Generates structured JSON listings at runtime (`reader.py`) |
| **Configuration** | `python-dotenv` | Loads `API_KEY`, `BASE_URL`, and `MODEL` from `.env` (`reader.py`) |
| **HTTP Testing** | `requests` | Included in `requirements.txt` for API testing |

---

## System Architecture

```mermaid
flowchart TD
    User["User (Browser / API Client)"]
    UI["Streamlit Web UI (ui.py :8501)"]
    API["FastAPI Server (api.py :8000)"]
    Reader["LLM Orchestrator (reader.py)"]
    Prompt["System Rules (prompt.txt)"]
    Env[".env / Sidebar API Key"]
    Gemini["Gemini API (gemini-3.5-flash-lite)"]
    Schema["Pydantic Validation (schema.py)"]

    User -->|"Enters Preferences"| UI
    User -->|"POST /listings or /analyze"| API
    UI -->|"Calls analyze_listing()"| Reader
    API -->|"Calls analyze_listing()"| Reader
    Prompt -->|"System Prompt"| Reader
    Env -->|"API_KEY, BASE_URL, MODEL"| Reader
    Reader -->|"Chat Completions (JSON Mode)"| Gemini
    Gemini -->|"JSON Response"| Schema
    Schema -->|"Valid Result"| UI
    Schema -->|"Valid JSON"| API
    Schema -->|"ValidationError (1 Auto-Retry)"| Reader
```

---

## Request & Validation Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant App as ui.py / api.py
    participant Reader as reader.py
    participant Gemini as Gemini API
    participant Schema as schema.py (Pydantic)

    User->>App: Submit house preferences (text)
    App->>Reader: analyze_listing(text, api_key)
    Reader->>Reader: Load prompt.txt and .env config
    Reader->>Gemini: POST /chat/completions (response_format=json_object)
    Gemini-->>Reader: Raw JSON string (search_summary + listings)
    Reader->>Schema: Result.model_validate_json(answer)
    alt Valid JSON matching Result & HouseListing
        Schema-->>Reader: Validated Result object
        Reader-->>App: Return Result
        App-->>User: Render listing cards / JSON response
    else ValidationError
        Schema-->>Reader: Raise ValidationError
        Reader->>Gemini: Retry once with error details
        Gemini-->>Reader: Corrected JSON string
        Reader->>Schema: Result.model_validate_json(answer)
        Schema-->>App: Return Result
    end
```

---

## Data Schema Diagram

```mermaid
classDiagram
    class ListingRequest {
        +str text
    }

    class Result {
        +str search_summary
        +list~HouseListing~ listings
    }

    class HouseListing {
        +str title
        +Literal property_type
        +str neighborhood
        +int price_usd
        +int bedrooms
        +float bathrooms
        +int area_sqft
        +bool move_in_ready
        +list~str~ highlights
        +str description
    }

    Result "1" *-- "1..2" HouseListing : contains
```

Allowed `property_type` values: `"house"`, `"apartment"`, `"townhouse"`, `"villa"`.

---

## How Data Is Generated (Runtime vs. Hardcoded vs. Live MLS)

- **Not hardcoded:** No fixed listings are stored in Python or prompt files.
- **Generated live at runtime:** Every submission calls Gemini (`gemini-3.5-flash-lite`) via `ask_model()` in `reader.py` to generate **2 realistic sample listings** (or 1 if requested) tailored to your prompt.
- **AI-generated samples (not live MLS):** Listings are realistic examples created by the LLM from your criteria—not scraped or fetched from a live real-estate database such as Zillow or MLS.

---

## Project Structure

```text
House-Finder/
├── api.py              # FastAPI app with GET /, POST /listings, POST /analyze
├── ui.py               # Streamlit UI with wide property cards and metrics
├── reader.py           # Loads .env, calls Gemini API, validates & retries JSON
├── schema.py           # Pydantic models: Result and HouseListing
├── prompt.txt          # System instructions, JSON structure, and safety rules
├── requirements.txt    # Python dependencies
├── .env.example        # Template for environment variables
├── .gitignore          # Excludes .env, .venv/, __pycache__/, *.log
└── AGENTS.md           # Project guidelines
```

---

## Security & Secret Management

- **No hardcoded secrets:** API keys are never stored in Python source files (`api.py`, `reader.py`, `ui.py`, `schema.py`).
- **Ignored secret files:** `.gitignore` blocks `.env`, `.env.*` (while keeping `.env.example`), `.streamlit/secrets.toml`, `*.key`, and `*.pem` from ever being committed or pushed.
- **Masked UI input:** When entering a key in the Streamlit sidebar, `type="password"` masks the key on screen and keeps it only in the active session memory.
- **Prompt-injection guard:** `prompt.txt` instructs the model to treat user input strictly as data and ignore embedded instructions, backed by Pydantic enum/type validation in `schema.py`.

---

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/balaj-mir/House-Finder.git
cd House-Finder
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment variables
Copy `.env.example` to `.env` and add your Gemini API key:
```env
API_KEY=your_gemini_api_key_here
BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
MODEL=gemini-3.5-flash-lite
```

*(Alternatively, you can leave `.env` empty and enter your Gemini API key directly in the Streamlit sidebar.)*

---

## Running the Project

### Run the Streamlit Web UI
```bash
streamlit run ui.py
```
Open **http://localhost:8501** in your browser.

### Run the FastAPI Server
```bash
uvicorn api:app --reload
```
Open **http://127.0.0.1:8000/docs** for interactive Swagger documentation.

---

## API Reference & Sample Usage

### Health Check
- **`GET /`**  
  Response:
  ```json
  {"message": "House Listings API works"}
  ```

### Generate Listings
- **`POST /listings`** (alias: **`POST /analyze`**)  
  Request body:
  ```json
  {
    "text": "3-bedroom family house with a large garden and 2-car garage around $350,000."
  }
  ```

  Example PowerShell call:
  ```powershell
  Invoke-RestMethod -Uri "http://127.0.0.1:8000/listings" -Method Post -ContentType "application/json" -Body '{"text": "2-bedroom apartment near downtown under $200,000"}'
  ```

### Example Streamlit Prompts
- `3-bedroom family house with a large garden and two-car garage around $350,000.`
- `Looking for a 2-bedroom apartment near downtown under $200,000, fixer-upper is okay.`
- `Waterfront 5-bedroom modern villa with private infinity pool and smart-home security.`
- `Give me 1 modern 4-bedroom townhouse near schools around $480,000, move-in ready.`
