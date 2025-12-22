from pydantic import BaseModel, Field
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
import re

from services.states import TranslationState
# from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state  # Ya no se usa con structured outputs


class PySparkTranslationTool(BaseModel):
    """Tool for translating SQL to PySpark or refactoring PySpark code"""
    
    pyspark_code: str = Field(description="PySpark DataFrame API code following corporate standards")
    translation_notes: str = Field(description="Summary of translation changes and best practices applied")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pyspark_code": "from pyspark.sql import functions as F\n\ndef process_data():\n    df = spark.read.table('catalog.schema.table')\n    result = df.filter(F.col('column') > 0).select('col1', 'col2')\n    return result\n\nprocess_data()",
                "translation_notes": "Applied predicate pushdown, used col() references, followed corporate naming conventions"
            }
        }


def extract_pyspark_from_response(response_text: str) -> str:
    """Extract PySpark code from markdown-formatted response"""
    try:
        # Look for Python code blocks
        python_pattern = r'```python\n?(.*?)\n?```'
        match = re.search(python_pattern, response_text, re.DOTALL | re.IGNORECASE)
        
        if match:
            return match.group(1).strip()
        
        # If no code block, return the whole response cleaned up
        return response_text.strip()
        
    except Exception as e:
        logger.error(f"Error extracting PySpark code: {e}")
        return response_text


def format_pyspark_translation_to_message(translation_data: Dict[str, Any]) -> str:
    """Format PySpark translation results into a user-friendly message"""
    try:
        pyspark_code = translation_data.get("pyspark_code", "")
        notes = translation_data.get("translation_notes", "No translation notes provided")
        
        message = f"""✨ **Traducción a PySpark Completada**

🔧 **Mejoras Aplicadas:**
{notes}

```python
{pyspark_code}
```

🎉 **Procesamiento completado exitosamente!** El código PySpark está listo para producción siguiendo las mejores prácticas corporativas."""
        
        return message
        
    except Exception as e:
        logger.error(f"Error formatting PySpark translation: {e}")
        return "Error: No se pudo formatear la traducción PySpark"


def process_pyspark_translation_node(state: TranslationState) -> Dict[str, Any]:
    """Process PySpark translation with structured output"""
    logger.info("Processing PySpark translation")

    try:
        # Extract structured output from state (Pydantic object)
        structured_output = state.get("pyspark_structured_output")

        if not structured_output:
            raise ValueError("No structured output found in state")

        # Extract data from Pydantic model
        raw_pyspark = structured_output.pyspark_code
        translation_notes = structured_output.translation_notes or "No translation notes provided"

        # Extract and clean the PySpark code
        cleaned_pyspark = extract_pyspark_from_response(raw_pyspark)

        # Prepare data dict for formatting
        translation_data = {
            "pyspark_code": cleaned_pyspark,
            "translation_notes": translation_notes
        }

        # Format translation results for user display
        formatted_message = format_pyspark_translation_to_message(translation_data)

        # Add formatted AI message to conversation
        current_messages = state.get("messages", [])
        current_messages.append(AIMessage(content=formatted_message))

        logger.info(f"Formatted PySpark translation message: {formatted_message}")
        # Prepare final result
        final_result = {
            "original_code": state.get("file_content", ""),
            "file_type": state.get("file_type", ""),
            "complexity_evaluation": state.get("complexity_evaluation", {}),
            "optimized_sql": state.get("optimized_sql"),
            "pyspark_code": cleaned_pyspark,
            "translation_notes": translation_notes,
            "user_email": state.get("user_email")
        }

        # Update state to route to archetype alignment
        state.update({
            "messages": current_messages,
            "pyspark_code": cleaned_pyspark,
            "current_step": "archetype_alignment",
            "dialog_state": "archetype_alignment",
            "waiting_for_response": False,
            "final_result": final_result,
            "processing_metadata": {
                **state.get("processing_metadata", {}),
                "translation_notes": translation_notes
            }
        })

        return state

    except Exception as e:
        logger.error(f"Error processing PySpark translation: {e}")
        current_messages = state.get("messages", [])
        current_messages.append(
            AIMessage(content=f"❌ Error procesando traducción PySpark: {str(e)}")
        )
        state.update({
            "messages": current_messages,
            "current_step": "error",
            "error_message": str(e)
        })
        return state