from pydantic import BaseModel, Field
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
import re

from services.states import TranslationState
# from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state  # Ya no se usa con structured outputs


class SQLOptimizationTool(BaseModel):
    """Tool for optimizing SQL queries"""
    
    optimized_sql: str = Field(description="Optimized SQL query following best practices")
    optimization_notes: str = Field(description="Summary of optimizations applied")
    
    class Config:
        json_schema_extra = {
            "example": {
                "optimized_sql": "WITH filtered_table AS (\n    SELECT col1, col2\n    FROM source_table\n    WHERE condition = 'value'\n)\nSELECT * FROM filtered_table;",
                "optimization_notes": "Applied predicate pushdown, replaced DISTINCT with GROUP BY, optimized JOIN order"
            }
        }


def extract_sql_from_response(response_text: str) -> str:
    """Extract SQL code from markdown-formatted response"""
    try:
        # Look for SQL code blocks
        sql_pattern = r'```sql\n?(.*?)\n?```'
        match = re.search(sql_pattern, response_text, re.DOTALL | re.IGNORECASE)
        
        if match:
            return match.group(1).strip()
        
        # If no code block, return the whole response cleaned up
        return response_text.strip()
        
    except Exception as e:
        logger.error(f"Error extracting SQL: {e}")
        return response_text


def format_sql_optimization_to_message(optimization_data: Dict[str, Any]) -> str:
    """Format SQL optimization results into a user-friendly message"""
    try:
        optimized_sql = optimization_data.get("optimized_sql", "")
        notes = optimization_data.get("optimization_notes", "No optimization notes provided")
        
        message = f"""🚀 **Optimización SQL Completada**

📝 **Optimizaciones Aplicadas:**
{notes}

```sql
{optimized_sql}
```

✅ **SQL optimizado** - Procediendo con la traducción a PySpark."""
        
        return message
        
    except Exception as e:
        logger.error(f"Error formatting SQL optimization: {e}")
        return "Error: No se pudo formatear la optimización SQL"


def process_sql_optimization_node(state: TranslationState) -> Dict[str, Any]:
    """Process SQL optimization with structured output"""
    logger.info("Processing SQL optimization")

    try:
        # Extract structured output from state (Pydantic object)
        structured_output = state.get("sql_structured_output")

        if not structured_output:
            raise ValueError("No structured output found in state")

        # Extract data from Pydantic model
        raw_sql = structured_output.optimized_sql
        optimization_notes = structured_output.optimization_notes or "No optimization notes provided"

        # Extract and clean the optimized SQL
        cleaned_sql = extract_sql_from_response(raw_sql)

        # Prepare data dict for formatting
        optimization_data = {
            "optimized_sql": cleaned_sql,
            "optimization_notes": optimization_notes
        }

        # Format optimization results for user display
        formatted_message = format_sql_optimization_to_message(optimization_data)

        # Add formatted AI message to conversation
        current_messages = state.get("messages", [])
        current_messages.append(AIMessage(content=formatted_message))

        # Update state with results
        state.update({
            "messages": current_messages,
            "optimized_sql": cleaned_sql,
            "current_step": "pyspark_translation",
            "dialog_state": "pyspark_translation",
            "waiting_for_response": False,
            "processing_metadata": {
                **state.get("processing_metadata", {}),
                "optimization_notes": optimization_notes
            }
        })

        return state

    except Exception as e:
        logger.error(f"Error processing SQL optimization: {e}")
        current_messages = state.get("messages", [])
        current_messages.append(
            AIMessage(content=f"❌ Error procesando optimización SQL: {str(e)}")
        )
        state.update({
            "messages": current_messages,
            "current_step": "error",
            "error_message": str(e)
        })
        return state