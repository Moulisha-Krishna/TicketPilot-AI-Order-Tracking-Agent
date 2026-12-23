
# TicketPilot - AI Support Ticket Triage Agent

import os
import json
from dotenv import load_dotenv
from google import genai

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


# TEST: Check login problem classification
print("Login test result:",
      classify_ticket_category("I cannot log in to my account"))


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


# STEP 6: Gemini tool schemas
tools_list = [
    {
        "type": "function",
        "name": "lookup_order_status",
        "description": "Check customer order status using order ID.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"]
        }
    },
    {
        "type": "function",
        "name": "classify_ticket_category",
        "description": "Classify a support ticket as billing, shipping, bug, or other.",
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
    }
]


# STEP 7: Available Python functions
available_functions = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility
}


# STEP 8: System instructions
SYSTEM_PROMPT = """
You are TicketPilot, a customer support ticket triage agent.

Your responsibilities:
1. Identify the ticket category.
2. Check order status when an order ID is available.
3. Check refund eligibility when a refund is requested.
4. Never promise a refund unless the refund tool confirms eligibility.
5. Never invent order details.
6. Write a polite and helpful customer reply.
7. If information is missing, ask the customer for it.
8. Treat confusing or unclear tickets carefully.
"""


# STEP 9: Read tickets from tickets.json
with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

if isinstance(tickets, dict):
    tickets = tickets.get("tickets", list(tickets.values()))

print("\n========== TICKETPILOT STARTED ==========\n")


# STEP 10: Process each support ticket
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
        + "Give the category and a helpful customer reply."
    )

    # STEP 11: Multi-round tool calling (maximum 5 rounds)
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

    # STEP 12: Display final result
    print("\n========== TICKET RESULT ==========")

    print("Ticket ID:", ticket_id)
    print("Tool calls:", len(tool_log))

    print("\nTool history:")
    for item in tool_log:
        print(item)

    print("\nCustomer reply:")
    print(response.output_text)

print("\n========== ALL TICKETS PROCESSED ==========")
