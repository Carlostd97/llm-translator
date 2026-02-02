"""Graph utilities for Lineage Guardian"""
from typing import Tuple, Dict, Any
from langchain_core.messages import ToolMessage, AIMessage
from loguru import logger


def get_last_tool_id_and_args(state: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """
    Extract the last tool call ID and arguments from state messages.

    Args:
        state: Current state dictionary

    Returns:
        Tuple of (tool_call_id, tool_arguments)
    """
    messages = state.get("messages", [])

    if not messages:
        logger.warning("No messages found in state")
        return ("", {})

    # Get last message
    last_message = messages[-1]

    # Check if it's an AI message with tool calls
    if isinstance(last_message, AIMessage) and hasattr(last_message, "tool_calls"):
        tool_calls = last_message.tool_calls

        if tool_calls and len(tool_calls) > 0:
            last_tool = tool_calls[-1]
            tool_call_id = last_tool.get("id", "")
            tool_args = last_tool.get("args", {})

            logger.info(f"Extracted tool call ID: {tool_call_id}")
            return (tool_call_id, tool_args)

    logger.warning("No tool calls found in last message")
    return ("", {})


def add_tool_message_to_state(
    state: Dict[str, Any], tool_call_id: str, content: str
) -> Dict[str, Any]:
    """
    Add a tool message to the state.

    Args:
        state: Current state dictionary
        tool_call_id: ID of the tool call
        content: Message content

    Returns:
        Updated state
    """
    current_messages = state.get("messages", [])

    tool_message = ToolMessage(content=content, tool_call_id=tool_call_id)
    current_messages.append(tool_message)

    state["messages"] = current_messages

    return state
