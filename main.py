import sys
from core.whatsapp_receiver import fetch_whatsapp_messages
from core.whatsapp_sender import send_whatsapp_message, save_whatsapp_draft
from core.supervisor import supervisor_langgraph
from core.state import WhatsAppState

from utils.logger import get_logger

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.columns import Columns
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn

logger = get_logger(__name__)
console = Console()


def display_header():
    console.print()
    console.print(
        Panel(
            Text(
                "💬 WHATSAPPFLOW AI — INTELLIGENT CHAT AUTOMATION",
                justify="center",
                style="bold green",
            ),
            border_style="green",
            subtitle="LangGraph-powered AI WhatsApp Assistant",
            subtitle_align="right",
        )
    )
    console.print()


def choose_tone() -> str:
    table = Table(title="Select Reply Style", show_header=True, header_style="bold cyan")
    table.add_column("Key", justify="center", style="bold green", width=5)
    table.add_column("Style Name", style="white")
    table.add_column("Description", style="dim")
    
    table.add_row("1", "Professional", "Polite, structured, and formal tone.")
    table.add_row("2", "Friendly", "Warm, casual, with emojis if appropriate.")
    table.add_row("3", "Brief", "Concise, direct, and to-the-point.")
    
    console.print(table)
    
    choice = Prompt.ask(
        "Choose style",
        choices=["1", "2", "3"],
        default="1"
    )
    
    styles = {
        "1": "Professional",
        "2": "Friendly",
        "3": "Brief"
    }
    
    return styles[choice]


def process_whatsapp_action(message: dict, your_name: str):
    console.print("\n[bold yellow]Actions Available:[/bold yellow]")
    console.print("  [[bold green]s[/bold green]] Send reply message")
    console.print("  [[bold blue]d[/bold blue]] Save message draft")
    console.print("  [[bold red]q[/bold red]] Quit without action")
    
    action = Prompt.ask(
        "\nChoose action",
        choices=["s", "d", "q"],
        default="s"
    ).lower()

    if action == "s":
        if send_whatsapp_message(message, your_name):
            console.print("\n[bold green]✓ WhatsApp message sent successfully.[/bold green]")
        else:
            console.print("\n[bold red]✗ Failed to send WhatsApp message.[/bold red]")

    elif action == "d":
        if save_whatsapp_draft(message, your_name):
            console.print("\n[bold blue]✓ Draft response saved successfully.[/bold blue]")
        else:
            console.print("\n[bold red]✗ Failed to save draft.[/bold red]")
            
    elif action == "q":
        console.print("\n[yellow]Exited without sending.[/yellow]")


def main():
    display_header()
    logger.info("Starting WhatsAppFlow AI...")

    your_name = Prompt.ask("Your Name", default="User")
    recipient_name = Prompt.ask("Default Recipient Name (for drafts)", default="Client")
    tone = choose_tone()

    # Load messages with spinner
    with console.status("[bold green]Connecting to WhatsApp Service and Fetching Recent Chats...", spinner="dots"):
        messages = fetch_whatsapp_messages()

    if not messages:
        console.print("[bold red]No messages found.[/bold red]")
        return

    # Display chats in a table
    table = Table(title="Recent WhatsApp Messages", show_header=True, header_style="bold green")
    table.add_column("No.", justify="center", style="bold green", width=5)
    table.add_column("Sender", style="bold cyan")
    table.add_column("Message Preview", style="white")
    table.add_column("Timestamp", style="dim")

    # Only show the latest 5 messages
    latest_messages = messages[-5:]

    for index, msg in enumerate(latest_messages, start=1):
        # Snippet preview
        body_preview = msg.get("message", "")
        if len(body_preview) > 60:
            body_preview = body_preview[:57] + "..."
            
        table.add_row(
            str(index),
            msg.get("sender_name", msg.get("sender", "Unknown")),
            body_preview,
            msg.get("timestamp", "").replace("T", " ")[:16]
        )

    console.print(table)

    choice = IntPrompt.ask(
        "\nChoose message number to process",
        choices=[i for i in range(1, len(latest_messages) + 1)],
        default=1
    ) - 1

    selected_message = latest_messages[choice]

    # Initialize state
    state = WhatsAppState()
    state.messages = [selected_message]
    state.current_message = selected_message

    console.print()
    with console.status("[bold blue]Analyzing message and generating response draft...", spinner="bouncingBar"):
        state = supervisor_langgraph(
            selected_message,
            state,
            your_name,
            recipient_name,
            tone
        )

    # Re-retrieve modified message with insights added
    if isinstance(state, dict):
        selected_message = state.get("current_message", selected_message)
    else:
        selected_message = getattr(state, "current_message", selected_message)

    # Format insights nicely
    category = selected_message.get("classification", "Unknown").upper()
    priority = selected_message.get("priority", 5)
    sentiment = selected_message.get("sentiment", "Neutral")
    summary = selected_message.get("summary", "No summary generated.")
    action_items = selected_message.get("action_items", [])

    # Color definitions
    priority_color = "red" if priority >= 7 else "yellow" if priority >= 4 else "green"
    sentiment_color = "green" if sentiment.lower() == "positive" else "red" if sentiment.lower() == "negative" else "yellow"
    category_color = "red" if category == "SPAM" else "green" if category == "PERSONAL" else "cyan"

    # Create visual panels
    chat_bubble_content = Text()
    chat_bubble_content.append(f"Sender: {selected_message.get('sender_name')} ({selected_message.get('sender')})\n", style="bold green")
    chat_bubble_content.append(f"Time: {selected_message.get('timestamp')}\n\n", style="dim")
    chat_bubble_content.append(selected_message.get("message", ""))
    
    incoming_panel = Panel(
        chat_bubble_content,
        title="📥 Incoming WhatsApp Message",
        border_style="green",
        expand=True
    )

    insights_content = Text()
    insights_content.append("Category:  ", style="bold")
    insights_content.append(f"{category}\n", style=f"bold {category_color}")
    insights_content.append("Priority:  ", style="bold")
    insights_content.append(f"{priority}/10\n", style=f"bold {priority_color}")
    insights_content.append("Sentiment: ", style="bold")
    insights_content.append(f"{sentiment}\n\n", style=f"bold {sentiment_color}")
    insights_content.append("Summary:\n", style="bold underline")
    insights_content.append(f"{summary}\n\n")
    
    if action_items:
        insights_content.append("Action Items:\n", style="bold underline")
        for item in action_items:
            insights_content.append(f"  • {item}\n", style="yellow")
            
    insights_panel = Panel(
        insights_content,
        title="🤖 AI Insights",
        border_style="blue",
        expand=True
    )

    # Render side-by-side panels
    console.print(Columns([incoming_panel, insights_panel], equal=True))
    console.print()

    # Outgoing Draft Panel
    draft_body = selected_message.get("response", "No response generated.")
    draft_panel = Panel(
        Text(draft_body, style="white"),
        title=f"📤 Generated WhatsApp Draft ({tone} Tone)",
        subtitle=f"Drafted by AI response agent for {your_name}",
        border_style="bold green",
        expand=True
    )
    console.print(draft_panel)

    # Process send/draft action
    process_whatsapp_action(selected_message, your_name)

    logger.info("WhatsApp processing completed successfully.")
    console.print("\n[bold green]🎉 Process completed. Goodbye![/bold green]\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[bold red]Process interrupted by user. Exiting...[/bold red]\n")
        sys.exit(0)