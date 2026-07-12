# WhatsAppFlow AI

A multi-agent WhatsApp chat assistant built with Python, LangGraph, Google Gemini, and optional Twilio API integration.

WhatsAppFlow AI automatically fetches recent incoming WhatsApp messages, classifies them, generates summaries, drafts context-aware replies, allows human approval/editing before sending, and logs replies in simulated (Mock) or real (API) mode.

---

## Features

### Smart Message Fetching
* Connects to WhatsApp to retrieve recent incoming messages.
* **Mock Mode (Default)**: Loads messages locally from `whatsapp_messages.json` for easy, instant offline development.
* **API Mode (Optional)**: Connects to Twilio WhatsApp API to process real inbound messages.

### AI Message Classification
Categorizes incoming WhatsApp messages into:
* Personal
* Meeting
* Support
* Sales
* Marketing
* Spam

### AI Message Summarization
* Generates concise text summaries.
* Extracts key information.
* Detects sender sentiment.

### Conversational AI Reply Generation
* Generates context-aware chat responses tailored to standard messaging lengths.
* Excludes formal email fields (subject lines, greetings, signatures).
* Supports multiple styles:
  * Professional
  * Friendly (warm tone, fits emojis)
  * Brief (concise, direct)

### Human-in-the-Loop Review
* Review generated responses directly in the terminal.
* Edit responses manually.
* Approve, save as a draft log, or trigger simulated/real delivery.

### Automated Message Delivery
* Sends approved responses via Twilio WhatsApp API in production.
* Simulates message delivery and logs records to `sent_messages.log` in Mock Mode.

---

## Tech Stack

### AI & Agents
* Google Gemini 2.5 Flash
* LangChain
* LangGraph

### Backend & UI
* Python 3.10+
* Rich (Premium visual terminal styling)
* dotenv
* Twilio Python Helper Library (optional for API mode)

---

## Project Architecture

```text
WhatsAppFlow AI

├── Filtering Agent
│   └── Classifies incoming message category

├── Priority Agent
│   └── Analyzes urgency level (1-10)

├── Summarization Agent
│   └── Summarizes chat content and extracts sentiment/action items

├── Response Agent
│   └── Generates chat-focused, contextual replies

├── Human Review Agent
│   └── Displays draft and allows final user editing/approval

└── Supervisor
    └── Orchestrates node traversal via LangGraph
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/SurendraReddy50/WhatsAppFlow-AI.git
cd WhatsAppFlow-AI
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate environment:

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create or update your `.env` file with new clean placeholders:

```env
# Gemini API Key (Required)
GEMINI_API_KEY=your_gemini_api_key_here

# WhatsApp Mode: 'mock' (local JSON simulated) or 'api' (Twilio API)
WHATSAPP_MODE=mock
WHATSAPP_PHONE_NUMBER=+1234567890

# Optional Twilio Credentials (Required ONLY if WHATSAPP_MODE=api)
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=whatsapp:+14155238886
```

---

## Running the Application

```bash
python main.py
```

The application runs interactively:
1. Prompts for your name and preferred reply style.
2. Fetches recent incoming messages (from `whatsapp_messages.json` or Twilio).
3. Renders a stylized list of messages in the console.
4. Walks you through the selected message to display classification, priority rating, sentiment, summary, and action items.
5. Displays a WhatsApp chat-bubble style draft for review.
6. Lets you approve & send, save to a draft log, or edit the content.

---

## Folder Structure

```text
WhatsAppFlow-AI/
│
├── agents/
│   ├── filtering_agent.py
│   ├── priority_agent.py
│   ├── summarization_agent.py
│   ├── response_agent.py
│   └── human_review_agent.py
│
├── core/
│   ├── whatsapp_receiver.py
│   ├── whatsapp_sender.py
│   ├── supervisor.py
│   └── state.py
│
├── utils/
│   ├── logger.py
│   └── formatter.py
│
├── whatsapp_messages.json
├── sent_messages.log
├── drafts.log
├── main.py
├── config.py
├── requirements.txt
└── README.md
```
