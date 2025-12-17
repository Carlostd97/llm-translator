from pydantic import BaseModel
from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableLambda
from langgraph.prebuilt import ToolNode
from typing import Callable
from services.states import TranslationState


class CompleteOrEscalate(BaseModel):
    """A tool to mark the current task as completed and/or to escalate control
    of the dialog to the main assistant, who can re-route the dialog based on
    the user's needs."""

    cancel: bool = True
    reason: str

    class Config:
        json_schema_extra = {
            "example": {
                "cancel": True,
                "reason": "User changed their mind about the current task.",
            },
            "example 2": {
                "cancel": True,
                "reason": "I have fully completed the task.",
            },
            "example 3": {
                "cancel": False,
                "reason": "I need to search for more information.",
            },
        }


def create_entry_node(assistant_name: str, new_dialog_state: str) -> Callable:
    def entry_node(state: TranslationState) -> dict:
        tool_call_id = state["messages"][-1].tool_calls[0]["id"]
        return {
            "messages": [
                ToolMessage(
                    content=(
                        f"The assistant is now the {assistant_name}. "
                        "Process the provided code following corporate standards. "
                        f"You are {assistant_name}, and the processing "
                        "is not complete until after you have successfully invoked "
                        "the appropriate tool. If there are any issues, call "
                        "the CompleteOrEscalate function. Do not mention who you "
                        "are - just process the code efficiently."
                    ),
                    tool_call_id=tool_call_id,
                )
            ],
            "dialog_state": new_dialog_state,
        }

    return entry_node


def handle_tool_error(state) -> dict:
    error = state.get("error")
    tool_calls = state["messages"][-1].tool_calls
    return {
        "messages": [
            ToolMessage(
                content=f"Error: {repr(error)}\n please fix your mistakes.",
                tool_call_id=tc["id"],
            )
            for tc in tool_calls
        ]
    }


def create_tool_node_with_fallback(tools: list) -> dict:
    return ToolNode(tools).with_fallbacks(
        [RunnableLambda(handle_tool_error)], exception_key="error"
    )


def pop_dialog_state(state: TranslationState) -> dict:
    """Pop the dialog stack and return to the main assistant."""
    messages = []
    if state["messages"][-1].tool_calls:
        messages.append(
            ToolMessage(
                content="Resuming dialog with the host assistant. Please reflect on the past conversation and assist the user as needed.",
                tool_call_id=state["messages"][-1].tool_calls[0]["id"],
            )
        )
    return {
        "dialog_state": "pop",
        "messages": messages,
    }


def get_last_tool_id_and_args(state: TranslationState) -> tuple[str, dict]:
    """Get the last tool call ID and arguments from the state"""
    tool_message = state["messages"][-1].tool_calls[0]
    tool_call_id = tool_message["id"]
    tool_args = tool_message["args"]
    return tool_call_id, tool_args


def add_tool_message_to_state(
    state: TranslationState, tool_call_id: str, message: str
) -> TranslationState:
    """Add a tool message to the state"""
    state["messages"].append(
        ToolMessage(
            content=message,
            tool_call_id=tool_call_id,
        )
    )
    return state