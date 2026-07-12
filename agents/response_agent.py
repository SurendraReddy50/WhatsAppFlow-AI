from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from config import GEMINI_API_KEY
from utils.formatter import format_whatsapp


def generate_response(
    message: dict,
    summary_data: dict,
    recipient_name: str,
    your_name: str,
    tone: str = "Professional"
):

    summary = summary_data.get("summary", "")
    sentiment = summary_data.get("sentiment", "Neutral")

    prompt_template = PromptTemplate(
        input_variables=[
            "sender",
            "content",
            "summary",
            "sentiment",
            "tone"
        ],
        template="""
You are an expert WhatsApp communication assistant.

Sender:
{sender}

Incoming Message:
{content}

Summary of Incoming:
{summary}

Sender Sentiment:
{sentiment}

Write a {tone} WhatsApp message reply.
Guidelines:
- Keep the response conversational, concise, and structured for WhatsApp/chat interface.
- Use natural language suitable for the tone (e.g. professional yet direct, or warm and friendly with appropriate emojis).
- Do NOT include formal email greetings (like "Dear Alice"), email subject lines, email headings, or formal email sign-offs.
- Write ONLY the body text of the response.
"""
    )

    prompt = prompt_template.format(
        sender=message.get("sender_name", message.get("sender", "")),
        content=message.get("message", ""),
        summary=summary,
        sentiment=sentiment,
        tone=tone
    )

    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.5
    )

    response = model.invoke(prompt)

    response_text = (
        response.content
        if hasattr(response, "content")
        else str(response)
    )

    return format_whatsapp(
        recipient_name=recipient_name,
        body=response_text,
        user_name=your_name
    )
