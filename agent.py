
import os
import json
from dotenv import load_dotenv
from google import genai
from policy_rag import search_policy_docs

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=api_key)

# Order database
orders = {
    "A101": {"customer": "Ravi", "status": "Shipped", "delivery": "Expected in 2 days", "payment": "Paid"},
    "A102": {"customer": "Priya", "status": "Delivered", "delivery": "Already delivered", "payment": "Paid"},
    "A103": {"customer": "Mouli", "status": "Processing", "delivery": "Expected in 4 days", "payment": "Paid"},
    "A104": {"customer": "Raju", "status": "Out for delivery", "delivery": "Expected today", "payment": "Paid"},
    "A105": {"customer": "Devi", "status": "Cancelled", "delivery": "Order cancelled", "payment": "Paid"},
    "A106": {"customer": "Arun", "status": "Delivered", "delivery": "Already delivered", "payment": "Paid"},
    "A107": {"customer": "Sita", "status": "Payment Failed", "delivery": "Not shipped", "payment": "Failed"},
    "A108": {"customer": "Kiran", "status": "Shipped", "delivery": "Expected soon", "payment": "Paid"},
    "A110": {"customer": "Rani", "status": "Delivered", "delivery": "Already delivered", "payment": "Paid"}
}


def lookup_order_status(order_id: str):
    return orders.get(order_id, {"error": "Order ID not found"})



def classify_ticket_category(text: str):
    text = text.lower()

    if any(word in text for word in [
        "payment", "paid", "refund", "money",
        "billing", "deducted"
    ]):
        return "billing"

    elif any(word in text for word in [
        "delivery", "delivered", "shipping",
        "package", "order", "wrong item",
        "received", "return", "cancel",
        "tracking"
    ]):
        return "shipping"

    elif any(word in text for word in [
        "crash", "error", "login", "log in",
        "website", "app", "password", "bug"
    ]):
        return "bug"

    return "other"



def check_refund_eligibility(order_id: str):
    order = orders.get(order_id)

    if order is None:
        return {"eligible": False, "reason": "Order not found"}

    if order["status"] == "Cancelled" and order["payment"] == "Paid":
        return {
            "eligible": True,
            "reason": "Order cancelled and payment completed"
        }

    return {
        "eligible": False,
        "reason": "Order does not meet refund conditions"
    }


def search_policy_tool(query: str, top_k: int = 3):
    results = search_policy_docs(query, top_k=top_k)

    return {
        "policy_results": [
            {
                "source": item["source"],
                "content": item["text"],
                "similarity": round(item["score"], 4)
            }
            for item in results
        ]
    }


tools_list = [
    {
        "type": "function",
        "name": "lookup_order_status",
        "description": "Check order status using order ID.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"]
        }
    },
    {
        "type": "function",
        "name": "classify_ticket_category",
        "description": "Classify ticket as billing, shipping, bug, or other.",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"]
        }
    },
    {
        "type": "function",
        "name": "check_refund_eligibility",
        "description": "Check whether an order is eligible for a refund.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"]
        }
    },
    {
        "type": "function",
        "name": "search_policy_docs",
        "description": "Search company policies about refunds, returns, cancellations, shipping, delivery and escalation. Use before answering policy questions.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "top_k": {"type": "integer"}
            },
            "required": ["query"]
        }
    }
]

available_functions = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility,
    "search_policy_docs": search_policy_tool
}

SYSTEM_PROMPT = """
You are TicketPilot, a customer support ticket triage agent.

1. Classify each ticket as billing, shipping, bug, or other.
2. Check order status when an order ID is provided.
3. Check refund eligibility when a refund is requested.
4. Search policy documents before answering policy questions.
5. Use only retrieved policy information for policy-related claims.
6. Mention the exact policy source filename in your reply.
7. Never invent policies, order details, or delivery promises.
8. If policy information is missing, say it cannot be confirmed.
9. Never promise a refund unless the refund tool confirms eligibility.
10. Write a polite and helpful customer reply.
"""

POLICY_WORDS = [
    "refund", "return", "cancel", "shipping",
    "delivery", "compensation", "policy"
]


def triage_ticket(ticket: dict):
    subject = ticket.get("subject", "").strip()
    body = ticket.get("body", "").strip()

    if not subject or not body:
        raise ValueError("Ticket subject and body cannot be empty.")

    ticket_text = subject + " " + body

    # Estimate confidence using the existing keyword classifier.
    category = classify_ticket_category(ticket_text)

    if category == "other":
        confidence = 0.45
    else:
        confidence = 0.85

    policy_related = any(
        word in ticket_text.lower() for word in POLICY_WORDS
    )

    tool_log = []
    previous_id = None

    user_input = (
        "Analyze this support ticket:\n"
        + json.dumps(ticket)
        + "\nUse the available tools when needed. "
        + "Search policy documents for policy-related questions. "
        + "Return a helpful customer reply with policy source filenames."
    )

    final_reply = ""

    for round_number in range(5):
        response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=user_input,
            tools=tools_list,
            system_instruction=SYSTEM_PROMPT,
            previous_interaction_id=previous_id
        )

        function_results = []

        for step in response.steps:
            if step.type == "function_call":
                if step.name not in available_functions:
                    raise RuntimeError("Unknown tool requested by agent.")

                arguments = step.arguments

                if isinstance(arguments, str):
                    arguments = json.loads(arguments)

                result = available_functions[step.name](**arguments)

                tool_log.append({
                    "tool": step.name,
                    "arguments": arguments,
                    "result": result
                })

                function_results.append({
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    "result": [
                        {
                            "type": "text",
                            "text": json.dumps(result)
                        }
                    ]
                })

        if not function_results:
            final_reply = response.output_text or ""
            break

        user_input = function_results
        previous_id = response.id

    else:
        raise RuntimeError("Agent reached the maximum tool-call limit.")

    # Safety guardrail: escalate instead of guessing.
    tools_used = [item["tool"] for item in tool_log]

    if confidence < 0.60 or (
        policy_related and "search_policy_docs" not in tools_used
    ):
        return {
            "ticket_id": ticket.get("id", ticket.get("ticket_id", "Unknown")),
            "category": category,
            "confidence": confidence,
            "reply": "Your ticket needs review by a human support agent. We will check the details and assist you.",
            "tools_used": tools_used,
            "tool_trace": tool_log,
            "outcome": "escalate_to_human"
        }

    return {
        "ticket_id": ticket.get("id", ticket.get("ticket_id", "Unknown")),
        "category": category,
        "confidence": confidence,
        "reply": final_reply,
        "tools_used": tools_used,
        "tool_trace": tool_log,
        "outcome": "completed"
    }
