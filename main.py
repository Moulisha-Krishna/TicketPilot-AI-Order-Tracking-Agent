
# TicketPilot - AI Order Tracking Agent

import os
import json
from dotenv import load_dotenv
from google import genai

# Step 1: Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=api_key)

# Step 2: Sample order database
orders = {
    "A101": {
        "customer": "Ravi",
        "status": "Shipped",
        "delivery": "Expected in 2 days"
    },
    "A102": {
        "customer": "Priya",
        "status": "Delivered",
        "delivery": "Already delivered"
    },
    "A103": {
        "customer": "Mouli",
        "status": "Processing",
        "delivery": "Expected in 4 days"
    },
    "A104": {
        "customer": "Raju",
        "status": "Out for delivery",
        "delivery": "Expected today"
    },
    "A105": {
        "customer": "Devi",
        "status": "Cancelled",
        "delivery": "Order cancelled"
    }
}

# Step 3: Function to check order status
def lookup_order_status(order_id: str) -> dict:
    if order_id in orders:
        return orders[order_id]
    else:
        return {"error": "Order ID not found"}

# Step 4: Define Gemini Tool Schema
ticket_tool = {
    "type": "function",
    "name": "lookup_order_status",
    "description": "Find the status of a customer order using its order ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The customer's order ID"
            }
        },
        "required": ["order_id"]
    }
}

# Step 5: Available Python functions
available_functions = {
    "lookup_order_status": lookup_order_status
}

# Step 6: Ask Gemini a question
user_input = input("Ask about your order: ")

previous_id = None

while True:
    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=user_input,
        tools=[ticket_tool],
        previous_interaction_id=previous_id
    )

    function_results = []

    # Step 7: Execute the requested function
    for step in response.steps:
        if step.type == "function_call":

            result = available_functions[step.name](
                **step.arguments
            )

            print("Function called:", step.name)
            print("Order details:", result)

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

# Step 8: Display final answer
print("\nTicketPilot Final Response:")
print(response.output_text)
