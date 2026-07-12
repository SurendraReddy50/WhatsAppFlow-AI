from core.state import WhatsAppState
from agents import (
    filtering_agent,
    summarization_agent,
    response_agent,
    human_review_agent
)

from agents.priority_agent import calculate_priority

from langgraph.graph import END, StateGraph


def supervisor_langgraph(
    message: dict,
    state: WhatsAppState,
    user_name: str,
    recipient_name: str,
    tone: str = "Professional"
) -> WhatsAppState:

    state.current_message = message

    def filtering_node(state: WhatsAppState):

        message = state.current_message

        classification = filtering_agent.filter_message(message)

        message["classification"] = classification

        return state

    def priority_node(state: WhatsAppState):

        message = state.current_message

        priority = calculate_priority(message)

        message["priority"] = priority

        return state

    def summarization_node(state: WhatsAppState):

        message = state.current_message

        analysis = summarization_agent.summarize_message(message)

        message["summary"] = analysis.get("summary", "")

        message["sentiment"] = analysis.get(
            "sentiment",
            "Neutral"
        )

        message["action_items"] = analysis.get(
            "action_items",
            []
        )

        return state

    def response_node(state: WhatsAppState):

        message = state.current_message

        response = response_agent.generate_response(
            message=message,
            summary_data={
                "summary": message.get("summary", ""),
                "sentiment": message.get("sentiment", "Neutral")
            },
            recipient_name=recipient_name,
            your_name=user_name,
            tone=tone
        )

        response = human_review_agent.review_message(
            message,
            response
        )

        message["response"] = response

        state.history.append(
            {
                "message_id": message.get("id"),
                "classification": message.get(
                    "classification"
                ),
                "priority": message.get("priority"),
                "sentiment": message.get(
                    "sentiment"
                )
            }
        )

        return state

    graph_builder = StateGraph(WhatsAppState)

    graph_builder.add_node(
        "filtering",
        filtering_node
    )

    graph_builder.add_node(
        "priority",
        priority_node
    )

    graph_builder.add_node(
        "summary",
        summarization_node
    )

    graph_builder.add_node(
        "response",
        response_node
    )

    def post_filter(state):

        message = state.current_message

        if message.get("classification") == "spam":
            return END

        return "priority"

    graph_builder.add_conditional_edges(
        "filtering",
        post_filter,
        {
            "priority": "priority",
            END: END
        }
    )

    graph_builder.add_edge(
        "priority",
        "summary"
    )

    graph_builder.add_edge(
        "summary",
        "response"
    )

    graph_builder.add_edge(
        "response",
        END
    )

    graph_builder.set_entry_point(
        "filtering"
    )

    graph = graph_builder.compile()

    return graph.invoke(state)
