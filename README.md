
# TicketPilot - AI Support Ticket Triage Agent

## Project Overview
TicketPilot is an AI-powered customer support ticket triage agent developed using Python and Google's Gemini API.

It automatically analyzes customer support tickets, identifies their categories, checks order status, verifies refund eligibility, and generates helpful customer replies.

## Features
- Reads customer support tickets from tickets.json.
- Classifies tickets into Billing, Shipping, Bug, or Other.
- Checks customer order status using order IDs.
- Checks refund eligibility.
- Uses Gemini AI for tool calling.
- Generates polite customer support replies.
- Supports multiple tool-calling rounds with a maximum of 5 rounds.
- Logs tool calls and their results.

## Technologies Used
- Python
- Google Gemini API
- Google GenAI SDK
- JSON
- Python-dotenv

## Project Files

- main.py - Main AI agent program.
- tickets.json - Sample customer support tickets.
- .env - Stores the Gemini API key.
- .gitignore - Prevents sensitive files from being uploaded.

## How to Run the Project

1. Install the required packages:

   pip install google-genai python-dotenv

2. Add your Gemini API key to the .env file:

   GEMINI_API_KEY=your_api_key

3. Run the program:

   python main.py

## Testing
The project was tested with 10 sample customer support tickets.

Testing includes:
- Ticket category classification.
- Order status lookup.
- Refund eligibility checking.
- Customer reply generation.
- Login issue classification correction.
- Five-round tool-calling safety limit.

## Conclusion
TicketPilot demonstrates how an AI agent can use Python functions and Gemini tool calling to automate customer support ticket analysis and generate helpful customer responses.
