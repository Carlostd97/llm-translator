from pydantic import BaseModel, Field
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
import re

from services.states import TranslationState
# from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state  # Ya no se usa con structured outputs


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
    """Process archetype alignment with structured output"""
    logger.info("Processing archetype alignment")

    try:
        # Extract structured output from state (Pydantic object)
        structured_output = state.get("archetype_structured_output")

        if not structured_output:
            raise ValueError("No structured output found in state")

        # Extract data from Pydantic model
        raw_archetype = structured_output.archetype_code
        alignment_notes = structured_output.alignment_notes or "No alignment notes provided"

        # Extract and clean the archetype code
        cleaned_archetype = extract_archetype_from_response(raw_archetype)

        # Prepare data dict for formatting
        alignment_data = {
            "archetype_code": cleaned_archetype,
            "alignment_notes": alignment_notes
        }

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
                "alignment_notes": alignment_notes
            }
        })

        return state

    except Exception as e:
        logger.error(f"Error processing archetype alignment: {e}")
        current_messages = state.get("messages", [])
        current_messages.append(
            AIMessage(content=f"❌ Error procesando alineación al arquetipo: {str(e)}")
        )
        state.update({
            "messages": current_messages,
            "current_step": "error",
            "error_message": str(e)
        })
        return state