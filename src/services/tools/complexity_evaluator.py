from pydantic import BaseModel, Field
from typing import Dict, Any, Literal
from langchain_core.messages import AIMessage
from loguru import logger

from services.states import TranslationState
from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state


class ComplexityEvaluationTool(BaseModel):
    """Tool for evaluating SQL/PySpark code complexity"""
    
    sources: int = Field(description="Number of unique data sources (tables, files)")
    subqueries: int = Field(description="Number of subqueries or intermediate DataFrames") 
    joins: int = Field(description="Number of explicit join operations")
    aggregations: int = Field(description="Number of aggregation operations (GROUP BY, groupBy)")
    complexity_level: Literal["SIMPLE", "INTERMEDIO", "COMPLEJO"] = Field(
        description="Overall complexity level based on thresholds"
    )
    summary: str = Field(description="Brief technical summary (max 25 words)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "sources": 3,
                "subqueries": 2, 
                "joins": 4,
                "aggregations": 1,
                "complexity_level": "SIMPLE",
                "summary": "Moderate complexity with multiple joins but simple aggregation patterns"
            }
        }


def format_complexity_evaluation_to_message(evaluation_data: Dict[str, Any]) -> str:
    """Format complexity evaluation results into a user-friendly message"""
    try:
        sources = evaluation_data.get("sources", 0)
        subqueries = evaluation_data.get("subqueries", 0) 
        joins = evaluation_data.get("joins", 0)
        aggregations = evaluation_data.get("aggregations", 0)
        level = evaluation_data.get("complexity_level", "UNKNOWN")
        summary = evaluation_data.get("summary", "No summary provided")
        
        # Emoji based on complexity level
        level_emoji = {
            "SIMPLE": "🟢",
            "INTERMEDIO": "🟡", 
            "COMPLEJO": "🔴"
        }.get(level, "⚪")
        
        message = f"""{level_emoji} **Evaluación de Complejidad: {level}**

📊 **Métricas Detectadas:**
• **Fuentes de datos:** {sources}
• **Subconsultas/DataFrames intermedios:** {subqueries}
• **Operaciones JOIN:** {joins}
• **Agregaciones:** {aggregations}

📝 **Resumen:** {summary}

✅ **Análisis completado** - Procediendo con el siguiente paso del procesamiento."""
        
        return message
        
    except Exception as e:
        logger.error(f"Error formatting complexity evaluation: {e}")
        return "Error: No se pudo formatear la evaluación de complejidad"


def process_complexity_evaluation_node(state: TranslationState) -> Dict[str, Any]:
    """Process complexity evaluation following the LangGraph pattern"""
    logger.info("Processing complexity evaluation")
    
    try:
        # Extract tool call data using utility function
        tool_call_id, evaluation_data = get_last_tool_id_and_args(state)

        # Add tool message confirmation to state
        state = add_tool_message_to_state(
            state, tool_call_id, "Complexity evaluation completed successfully."
        )
        
        # Format evaluation results for user display
        formatted_message = format_complexity_evaluation_to_message(evaluation_data)
        
        # Add formatted AI message to conversation
        current_messages = state.get("messages", [])
        current_messages.append(AIMessage(content=formatted_message))
        
        # Update state with results
        state.update({
            "messages": current_messages,
            "complexity_evaluation": evaluation_data,
            "current_step": "sql_optimization" if state["file_type"] == "sql" else "pyspark_translation",
            "dialog_state": "sql_optimization" if state["file_type"] == "sql" else "pyspark_translation",
            "waiting_for_response": False
        })
        
        return state
        
    except Exception as e:
        logger.error(f"Error processing complexity evaluation: {e}")
        tool_call_id, _ = get_last_tool_id_and_args(state)
        return add_tool_message_to_state(
            state, tool_call_id, f"Error processing complexity evaluation: {str(e)}"
        )