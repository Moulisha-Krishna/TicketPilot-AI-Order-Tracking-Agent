
from fastapi import FastAPI, HTTPException, Request
from collections import defaultdict
import logging
import time

from agent import triage_ticket

app = FastAPI(title="TicketPilot API")

# Logging
logging.basicConfig(
    filename="triage.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

# Rate limiting: 5 requests per minute
request_times = defaultdict(list)
RATE_LIMIT = 5
TIME_WINDOW = 60


@app.get("/")
def home():
    return {
        "message": "Welcome to TicketPilot API",
        "status": "running"
    }


@app.post("/triage")
def triage(ticket: dict, request: Request):

    # Rate limiting
    client_ip = request.client.host if request.client else "unknown"
    current_time = time.time()

    request_times[client_ip] = [
        t for t in request_times[client_ip]
        if current_time - t < TIME_WINDOW
    ]

    if len(request_times[client_ip]) >= RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later."
        )

    request_times[client_ip].append(current_time)

    # Input validation
    subject = ticket.get("subject")
    body = ticket.get("body")

    if not isinstance(subject, str) or not subject.strip():
        raise HTTPException(
            status_code=422,
            detail="Ticket subject cannot be empty."
        )

    if not isinstance(body, str) or not body.strip():
        raise HTTPException(
            status_code=422,
            detail="Ticket body cannot be empty."
        )

    # Process ticket safely
    try:
        result = triage_ticket(ticket)

        logging.info(
            "Ticket ID: %s | Category: %s | Tools: %s | Outcome: %s",
            result["ticket_id"],
            result["category"],
            result["tools_used"],
            result["outcome"]
        )

        return result

    except Exception:
        logging.exception("Ticket processing failed")

        raise HTTPException(
            status_code=503,
            detail="Ticket could not be processed. Please try again later."
        )
