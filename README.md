# TicketPilot – AI Order Tracking Agent

## Project Description
TicketPilot is an AI-powered order tracking agent built using Python and Google Gemini API. It helps users check their order status by entering an order ID.

## Features
- Checks order status using order ID.
- Shows customer details.
- Provides delivery information.
- Identifies invalid order IDs.
- Uses Gemini AI function calling.
- Accepts questions from users.

## Technologies Used
- Python
- Google Gemini API
- Google GenAI
- Python-dotenv
- VS Code

## Sample Order IDs
- A101
- A102
- A103
- A104
- A105

## How to Run the Project

1. Install Python.
2. Install required libraries:
   `pip install google-genai python-dotenv`
3. Create a `.env` file and add your Gemini API key:
   `GEMINI_API_KEY=your_api_key`
4. Run the program:
   `python main.py`

## Project Output
The agent checks the order and gives a natural-language response with customer name, order status, and expected delivery.

## Author
Created as a Python AI tool-calling project.