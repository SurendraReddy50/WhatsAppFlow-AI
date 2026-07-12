from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GEMINI_API_KEY
from utils.logger import get_logger
from utils.formatter import clean_text

logger = get_logger(__name__)


def filter_message(message: dict) -> str:

    prompt_template = PromptTemplate(
        input_variables=["sender", "content"],
        template="""
You are a WhatsApp message classification assistant.

Sender:
{sender}

Content:
{content}

Classify this message into ONE category only:

- spam
- meeting
- support
- sales
- marketing
- personal

Return ONLY the category name.
"""
    )

    prompt = prompt_template.format(
        sender=message.get("sender_name", message.get("sender", "")),
        content=message.get("message", "")
    )

    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0.2
    )

    result = model.invoke(prompt)

    classification = clean_text(str(result.content if hasattr(result, "content") else result)).lower()

    logger.debug("Classification Result: %s", classification)

    categories = ["spam", "meeting", "support", "sales", "marketing", "personal"]
    for category in categories:
        if category in classification:
            return category

    return "personal"
