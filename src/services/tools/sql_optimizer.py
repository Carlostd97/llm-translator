from pydantic import BaseModel, Field
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
import re

from services.states import TranslationState
from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state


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
    """Process SQL optimization following the LangGraph pattern"""
    logger.info("Processing SQL optimization")
    
    try:
        # Extract tool call data using utility function
        tool_call_id, optimization_data = get_last_tool_id_and_args(state)
        
        # Extract and clean the optimized SQL
        raw_sql = optimization_data.get("optimized_sql", "")
        cleaned_sql = extract_sql_from_response(raw_sql)
        optimization_data["optimized_sql"] = cleaned_sql
        
        # Add tool message confirmation to state
        state = add_tool_message_to_state(
            state, tool_call_id, "SQL optimization completed successfully."
        )
        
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
                "optimization_notes": optimization_data.get("optimization_notes", "")
            }
        })
        
        return state
        
    except Exception as e:
        logger.error(f"Error processing SQL optimization: {e}")
        tool_call_id, _ = get_last_tool_id_and_args(state)
        return add_tool_message_to_state(
            state, tool_call_id, f"Error processing SQL optimization: {str(e)}"
        )