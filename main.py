
# TicketPilot - AI Support Ticket Triage Agent with RAG

import os
import json
from dotenv import load_dotenv
from google import genai

# WEEK 3: Import policy search from policy_rag.py
from policy_rag import search_policy_docs

# STEP 1: Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=api_key)


# STEP 2: Sample order database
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


# STEP 3: Check order status
def lookup_order_status(order_id: str):
    return orders.get(order_id, {"error": "Order ID not found"})


# STEP 4: Classify ticket category
def classify_ticket_category(text: str):
    text = text.lower()

    if any(word in text for word in
           ["payment", "paid", "refund", "money", "billing", "deducted"]):
        return "billing"

    elif any(word in text for word in
             ["delivery", "delivered", "shipping", "package", "order"]):
        return "shipping"

    elif any(word in text for word in
             ["crash", "error", "login", "log in", "website", "app", "password", "bug"]):
        return "bug"

    return "other"


# STEP 5: Check refund eligibility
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


# WEEK 3 - STEP 6: Search company policy documents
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


# STEP 7: Gemini tool schemas
tools_list = [
    {
        "type": "function",
        "name": "lookup_order_status",
        "description": "Check customer order status using order ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"}
            },
            "required": ["order_id"]
        }
    },
    {
        "type": "function",
        "name": "classify_ticket_category",
        "description": "Classify a support ticket as billing, shipping, bug, or other.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}
            },
            "required": ["text"]
        }
    },
    {
        "type": "function",
        "name": "check_refund_eligibility",
        "description": "Check whether an order is eligible for a refund.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"}
            },
            "required": ["order_id"]
        }
    },
    {
        "type": "function",
        "name": "search_policy_docs",
        "description": "Search company policy documents for rules about refunds, returns, cancellations, shipping, delivery, and escalation. Use this before answering policy-related questions.",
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


# STEP 8: Available Python functions
available_functions = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility,
    "search_policy_docs": search_policy_tool
}


# STEP 9: System instructions
SYSTEM_PROMPT = """
You are TicketPilot, a customer support ticket triage agent.

Your responsibilities:

1. Identify the ticket category.
2. Check order status when an order ID is available.
3. Check refund eligibility when a refund is requested.
4. Before answering questions about refunds, returns, cancellations,
   shipping, delivery timelines, or escalation, call search_policy_docs.
5. Base policy-related answers only on the retrieved policy documents.
6. Mention the exact policy source filename in your customer reply.
7. Never invent company policies or delivery promises.
8. If no relevant policy information is found, honestly say that
   the policy information could not be confirmed.
9. Never promise a refund unless the refund tool confirms eligibility.
10. Never invent order details.
11. Write a polite and helpful customer reply.
12. If information is missing, ask the customer for it.
13. Treat confusing or unclear tickets carefully.
"""


# STEP 10: Read tickets from tickets.json
with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

if isinstance(tickets, dict):
    tickets = tickets.get("tickets", list(tickets.values()))

print("\n========== TICKETPILOT WEEK 3 STARTED ==========\n")


# STEP 11: Process each support ticket
for ticket in tickets:

    ticket_id = ticket.get("ticket_id", ticket.get("id", "Unknown"))

    ticket_text = " ".join(
        str(value) for value in ticket.values()
        if value is not None
    )

    print("\n-----------------------------------")
    print("Ticket ID:", ticket_id)
    print("Ticket:", ticket_text)

    tool_log = []
    previous_id = None

    user_input = (
        "Analyze this support ticket:\n"
        + json.dumps(ticket)
        + "\nUse the available tools when needed. "
        + "Search policy documents before making policy-related claims. "
        + "Give the category and a helpful customer reply with policy sources."
    )

    # STEP 12: Multi-round tool calling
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

                print("\nTool called:", step.name)
                print("Arguments:", step.arguments)

                if step.name in available_functions:
                    result = available_functions[step.name](
                        **step.arguments
                    )
                else:
                    result = {"error": "Unknown tool"}

                print("Tool result:", result)

                tool_log.append({
                    "tool": step.name,
                    "arguments": step.arguments,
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
            break

        user_input = function_results
        previous_id = response.id

    else:
        print("\nSafety limit reached: Maximum 5 tool rounds.")

    # STEP 13: Display final result
    print("\n========== TICKET RESULT ==========")

    print("Ticket ID:", ticket_id)
    print("Tool calls:", len(tool_log))

    print("\nTool history:")
    for item in tool_log:
        print(item)

    print("\nCustomer reply:")
    print(response.output_text)

print("\n========== ALL TICKETS PROCESSED ==========")
