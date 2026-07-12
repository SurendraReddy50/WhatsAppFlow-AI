import json
import os
from config import WHATSAPP_MODE, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER
from utils.logger import get_logger

logger = get_logger(__name__)

def fetch_whatsapp_messages() -> list:
    """
    Fetches recent WhatsApp messages.
    If WHATSAPP_MODE is 'api' and Twilio is configured, it will attempt to fetch messages.
    Otherwise, it falls back to loading messages from 'whatsapp_messages.json'.
    """
    logger.info("Initializing WhatsApp receiver (Mode: %s)...", WHATSAPP_MODE)

    if WHATSAPP_MODE == "api" and TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
        try:
            # Twilio API integration skeleton
            from twilio.rest import Client
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            
            # Fetch recent incoming messages to our WhatsApp number
            twilio_messages = client.messages.list(
                to=TWILIO_PHONE_NUMBER,
                limit=10
            )
            
            messages = []
            for msg in twilio_messages:
                # Only process incoming messages (not sent from us)
                if msg.direction == "inbound":
                    messages.append({
                        "id": msg.sid,
                        "sender": msg.from_,
                        "sender_name": "WhatsApp Contact",
                        "message": msg.body,
                        "timestamp": msg.date_sent.isoformat() if msg.date_sent else ""
                    })
            logger.info("Fetched %d WhatsApp messages via Twilio.", len(messages))
            return messages
            
        except ImportError:
            logger.warning("Twilio package not installed. Falling back to Mock Mode.")
        except Exception as e:
            logger.error("Failed to fetch messages via Twilio API: %s. Falling back to Mock Mode.", e)

    # Mock Mode Fallback
    logger.info("Loading mock messages from whatsapp_messages.json...")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "whatsapp_messages.json")
    
    if not os.path.exists(json_path):
        logger.error("whatsapp_messages.json not found at: %s", json_path)
        return []

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            messages = json.load(f)
        logger.info("Successfully loaded %d messages from local mock database.", len(messages))
        return messages
    except Exception as e:
        logger.error("Failed to parse whatsapp_messages.json: %s", e)
        return []
