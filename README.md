
# TicketPilot - AI Support Ticket Triage Agent

## Project Overview

TicketPilot is an AI-powered customer support ticket triage agent developed using Python and Google's Gemini API.

It automatically analyzes customer support tickets, identifies their categories, checks order status, verifies refund eligibility, retrieves relevant company policies, and generates helpful customer replies.

The project combines AI tool calling, Retrieval-Augmented Generation (RAG), and FastAPI to provide policy-grounded customer support.

## Features

- Reads customer support tickets from JSON files.
- Classifies tickets into Billing, Shipping, Bug, or Other.
- Checks customer order status using order IDs.
- Checks refund eligibility.
- Uses Gemini AI for tool calling.
- Retrieves relevant company policies using RAG.
- Generates policy-grounded customer support replies.
- Provides a REST API using FastAPI.
- Validates ticket inputs.
- Implements rate limiting (5 requests per minute).
- Handles errors safely.
- Logs ticket processing details.
- Evaluates ticket classification accuracy.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- FastAPI
- Uvicorn
- JSON
- Python-dotenv
- Retrieval-Augmented Generation (RAG)

## Project Files

- main.py - Main AI agent program.
- agent.py - Ticket classification and triage logic.
- api.py - FastAPI application.
- policy_rag.py - Policy document retrieval and embeddings.
- tickets.json - Sample customer support tickets.
- eval_tickets.json - Evaluation dataset.
- evaluate.py - Evaluates ticket classification accuracy.
- policies/ - Contains company policy text documents.
- embeddings_cache.json - Stores cached policy embeddings.
- triage.log - Stores API processing logs.
- .env - Stores the Gemini API key.
- .gitignore - Prevents sensitive files from being uploaded.

## How to Run the Project

### 1. Install Required Packages

```bash
pip install google-genai python-dotenv fastapi uvicorn
```

### 2. Configure Gemini API Key

Add your API key to the `.env` file:

```env
GEMINI_API_KEY=your_api_key
```

### 3. Run the AI Agent

```bash
python main.py
```

### 4. Run the API

```bash
python -m uvicorn api:app --reload
```

### 5. Open API Documentation

Open the following URL in your browser:

http://127.0.0.1:8000/docs

## Testing and Evaluation

The project was tested using 10 sample customer support tickets.

Evaluation Results:

- Total test cases: 10
- Passed: 10
- Failed: 0
- Accuracy: 100%

Testing includes:

- Ticket category classification.
- Order status lookup.
- Refund eligibility checking.
- Policy document retrieval.
- Customer reply generation.
- API input validation.
- Rate limiting.
- Safe error handling.
- Logging.

## Conclusion

TicketPilot demonstrates how AI agents can automate customer support operations using Python, Gemini tool calling, RAG, and FastAPI.

The project combines intelligent ticket classification, policy-based responses, API integration, evaluation, and safety guardrails to build a practical AI-powered customer support system.