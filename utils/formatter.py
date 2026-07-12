def clean_text(text: str) -> str:
    """
    Cleans multiple spaces and joins into a single line.
    """
    return " ".join(text.split())


def format_whatsapp(
    recipient_name: str,
    body: str,
    user_name: str
) -> str:
    """
    Formats the WhatsApp reply message.
    Unlike emails, WhatsApp replies do not need email subjects, formal headers, or static email sign-offs.
    This returns the trimmed chat message response directly.
    """
    return body.strip()
