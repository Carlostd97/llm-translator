from pydantic import BaseModel, Field
from typing import Dict, Any, Literal
from langchain_core.messages import AIMessage
from loguru import logger

from services.states import TranslationState
# from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state  # Ya no se usa con structured outputs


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
    """Process complexity evaluation with structured output"""
    logger.info("Processing complexity evaluation")

    try:
        # Extract structured output from state (Pydantic object)
        structured_output = state.get("complexity_structured_output")

        if not structured_output:
            raise ValueError("No structured output found in state")

        # Extract data from Pydantic model
        evaluation_data = {
            "sources": structured_output.sources,
            "subqueries": structured_output.subqueries,
            "joins": structured_output.joins,
            "aggregations": structured_output.aggregations,
            "complexity_level": structured_output.complexity_level,
            "summary": structured_output.summary
        }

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
        current_messages = state.get("messages", [])
        current_messages.append(
            AIMessage(content=f"❌ Error procesando evaluación de complejidad: {str(e)}")
        )
        state.update({
            "messages": current_messages,
            "current_step": "error",
            "error_message": str(e)
        })
        return state