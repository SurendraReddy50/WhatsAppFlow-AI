import os
import time
from config import WHATSAPP_MODE, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER
from utils.logger import get_logger
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

logger = get_logger(__name__)
console = Console()

def send_whatsapp_message(message: dict, user_name: str) -> bool:
    """
    Sends a WhatsApp message reply.
    In 'api' mode, uses Twilio to send the message to the recipient's phone number.
    In 'mock' mode, simulates the sending process and writes the sent message to a log file.
    """
    recipient_phone = message.get("sender", "")
    recipient_name = message.get("sender_name", "Unknown Contact")
    reply_body = message.get("response", "").strip()

    if not reply_body:
        logger.error("No reply message body generated to send.")
        return False

    logger.info("Preparing to send WhatsApp message to %s (%s)...", recipient_name, recipient_phone)

    if WHATSAPP_MODE == "api" and TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
        try:
            from twilio.rest import Client
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            
            # Twilio WhatsApp numbers require the "whatsapp:" prefix
            to_number = recipient_phone
            if not to_number.startswith("whatsapp:"):
                to_number = f"whatsapp:{to_number}"
                
            from_number = TWILIO_PHONE_NUMBER
            if not from_number.startswith("whatsapp:"):
                from_number = f"whatsapp:{from_number}"

            # Simulate sending animation in terminal for visual wow
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                transient=True
            ) as progress:
                progress.add_task(description=f"Sending WhatsApp message to {recipient_name} via Twilio...", total=None)
                time.sleep(1) # short visual pause
                
                client.messages.create(
                    body=reply_body,
                    from_=from_number,
                    to=to_number
                )
            
            logger.info("WhatsApp message successfully sent via Twilio to %s.", recipient_phone)
            return True
            
        except ImportError:
            logger.warning("Twilio package not installed. Falling back to Mock sending.")
        except Exception as e:
            logger.error("Failed to send WhatsApp message via Twilio API: %s. Falling back to Mock sending.", e)

    # Mock Mode Sending
    try:
        # Visual progress representation
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            progress.add_task(description=f"Simulating WhatsApp message delivery to {recipient_name}...", total=None)
            time.sleep(1.5)

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        log_path = os.path.join(base_dir, "sent_messages.log")
        
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = (
            f"=========================================\n"
            f"TIMESTAMP: {timestamp}\n"
            f"TO: {recipient_name} ({recipient_phone})\n"
            f"FROM: {user_name} (You)\n"
            f"MESSAGE:\n{reply_body}\n"
            f"STATUS: DELIVERED (Simulated)\n"
            f"=========================================\n\n"
        )
        
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(log_entry)
            
        logger.info("Simulated WhatsApp message logged to %s", log_path)
        return True
    except Exception as e:
        logger.error("Failed to log simulated WhatsApp message: %s", e)
        return False


def save_whatsapp_draft(message: dict, user_name: str) -> bool:
    """
    Saves the generated WhatsApp response as a draft locally.
    """
    recipient_phone = message.get("sender", "")
    recipient_name = message.get("sender_name", "Unknown Contact")
    reply_body = message.get("response", "").strip()

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            progress.add_task(description=f"Saving draft for {recipient_name}...", total=None)
            time.sleep(1)

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        drafts_path = os.path.join(base_dir, "drafts.log")
        
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = (
            f"=========================================\n"
            f"TIMESTAMP: {timestamp}\n"
            f"DRAFT FOR: {recipient_name} ({recipient_phone})\n"
            f"BY: {user_name}\n"
            f"MESSAGE:\n{reply_body}\n"
            f"STATUS: DRAFT SAVED\n"
            f"=========================================\n\n"
        )
        
        with open(drafts_path, "a", encoding="utf-8") as f:
            f.write(log_entry)
            
        logger.info("WhatsApp draft saved to %s", drafts_path)
        return True
    except Exception as e:
        logger.error("Failed to save draft: %s", e)
        return False
