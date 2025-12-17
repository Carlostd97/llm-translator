from pydantic import BaseModel, Field
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
import re

from services.states import TranslationState
from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state


class ArchetypeAlignmentTool(BaseModel):
    """Tool for aligning PySpark code to corporate archetype standards"""
    
    archetype_code: str = Field(description="PySpark code aligned to corporate archetype structure")
    alignment_notes: str = Field(description="Brief summary of applied archetype changes (max 40-60 words)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "archetype_code": "```python\nfrom pyspark_archetype.parameters.process_parameter import Joins\nfrom pyspark_archetype.transformation.reader import Reader\n\nclass Transformation(BaseTransformer, Joins):\n    def __init__(self):\n        self._reader = Reader()\n        self._writer = Writer()\n    \n    def transformer(self):\n        pass\n```",
                "alignment_notes": "Restructured to follow archetype class pattern with proper Reader/Writer initialization and transformer orchestration"
            }
        }


def extract_archetype_from_response(response_text: str) -> str:
    """Extract archetype code from markdown-formatted response"""
    try:
        # Look for Python code blocks
        python_pattern = r'```python\n?(.*?)\n?```'
        match = re.search(python_pattern, response_text, re.DOTALL | re.IGNORECASE)
        
        if match:
            return match.group(1).strip()
        
        # If no code block, return the whole response cleaned up
        return response_text.strip()
        
    except Exception as e:
        logger.error(f"Error extracting archetype code: {e}")
        return response_text


def format_archetype_alignment_to_message(data: Dict[str, Any]) -> str:
    """Format archetype alignment results into a user-friendly message without dumping code"""
    try:
        notes = data.get("alignment_notes", "No alignment notes provided")
        
        message = f"""🏗️ **Alineación al Arquetipo Completada**

🔧 **Cambios Aplicados:**
{notes}

🎉 **Código alineado exitosamente al arquetipo corporativo!**"""
        
        return message
        
    except Exception as e:
        logger.error(f"Error formatting archetype alignment: {e}")
        return "Error: No se pudo formatear la alineación al arquetipo"


def process_archetype_alignment_node(state: TranslationState) -> Dict[str, Any]:
    """Process archetype alignment following the LangGraph pattern"""
    logger.info("Processing archetype alignment")
    
    try:
        # Extract tool call data using utility function
        tool_call_id, alignment_data = get_last_tool_id_and_args(state)
        
        # Extract and clean the archetype code
        raw_archetype = alignment_data.get("archetype_code", "")
        cleaned_archetype = extract_archetype_from_response(raw_archetype)
        alignment_data["archetype_code"] = cleaned_archetype
        
        # Add tool message confirmation to state
        state = add_tool_message_to_state(
            state, tool_call_id, "Archetype alignment completed successfully."
        )
        
        # Format alignment results for user display (without code)
        formatted_message = format_archetype_alignment_to_message(alignment_data)
        
        # Add formatted AI message to conversation
        current_messages = state.get("messages", [])
        current_messages.append(AIMessage(content=formatted_message))
        
        # Prepare final result with archetype_code included
        final_result = {
            "original_code": state.get("file_content", ""),
            "file_type": state.get("file_type", ""),
            "complexity_evaluation": state.get("complexity_evaluation", {}),
            "optimized_sql": state.get("optimized_sql"),
            "pyspark_code": state.get("pyspark_code", ""),
            "translation_notes": state.get("processing_metadata", {}).get("translation_notes", ""),
            "archetype_code": cleaned_archetype,
            "user_email": state.get("user_email")
        }
        
        # Update state with final results
        state.update({
            "messages": current_messages,
            "archetype_code": cleaned_archetype,
            "current_step": "completed",
            "dialog_state": "initial",  # Reset for potential new processing
            "waiting_for_response": False,
            "final_result": final_result,
            "processing_metadata": {
                **state.get("processing_metadata", {}),
                "alignment_notes": alignment_data.get("alignment_notes", "")
            }
        })
        
        return state
        
    except Exception as e:
        logger.error(f"Error processing archetype alignment: {e}")
        tool_call_id, _ = get_last_tool_id_and_args(state)
        return add_tool_message_to_state(
            state, tool_call_id, f"Error processing archetype alignment: {str(e)}"
        )