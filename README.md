# AI Order & Delivery Resolution API

A lightweight **FastAPI + LLM** microservice demonstrating structured JSON outputs (`Pydantic`) and business-rule-driven ticket triage for hyperlocal food and e-commerce delivery platforms.

## Architecture Overview

```mermaid
flowchart LR
    A[Customer Support Ticket] --> B[FastAPI Endpoint /triage-ticket]
    B --> C[Pydantic Input Validation]
    C --> D[Gemini 2.5 Flash + Business Rules]
    D --> E[Structured JSON Response]
```

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your API key:**
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```

3. **Run the server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Test via Swagger UI:**
   Open `http://127.0.0` and test the `POST /triage-ticket` endpoint.
