from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from config import GEMINI_API_KEY


def calculate_priority(message: dict) -> int:

    prompt = PromptTemplate(
        input_variables=["sender", "content"],
        template="""
Rate the urgency of this WhatsApp message from 1 to 10.

1 = not important / casual chat
10 = extremely urgent / requires immediate action

Sender:
{sender}

Content:
{content}

Return ONLY a single integer number.
"""
    )

    formatted = prompt.format(
        sender=message.get("sender_name", message.get("sender", "")),
        content=message.get("message", "")
    )

    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.2
    )

    response = model.invoke(formatted)

    text = (
        response.content
        if hasattr(response, "content")
        else str(response)
    )

    try:
        return int(text.strip())
    except:
        return 5
