"""Lineage Guardian Graph - LangGraph workflow for data lineage analysis"""
from langgraph.graph import StateGraph, END, START
from langchain_core.messages import AIMessage
from loguru import logger
from typing import Dict, Any

from services.states import LineageState
from services.chains.lineage_chain import create_lineage_analysis_chain
from services.tools.lineage_analyzer import process_lineage_analysis_node


# Create chain
lineage_analysis_chain = create_lineage_analysis_chain()


def entry_point(state: LineageState) -> Dict[str, Any]:
    """Entry point for the lineage analysis process"""
    logger.info("Starting Lineage Guardian analysis process")

    show_create_table = state.get("show_create_table", "")
    source_code = state.get("source_code", "")
    code_type = state.get("code_type", "sql")
    table_name = state.get("table_name", "")

    if not show_create_table.strip() or not source_code.strip():
        return {
            "messages": [
                AIMessage(
                    content="❌ Error: Se requieren tanto el SHOW CREATE TABLE como el código fuente."
                )
            ],
            "current_step": "error",
            "error_message": "Missing required inputs",
        }

    welcome_message = f"""🛡️ **Lineage Guardian - Iniciando Análisis de Trazabilidad**

📊 **Tabla destino:** {table_name if table_name else 'No especificada'}
📝 **Tipo de código:** {code_type.upper()}
📏 **Tamaño del esquema:** {len(show_create_table)} caracteres
📏 **Tamaño del código:** {len(source_code)} caracteres

🔍 **Proceso:**
1. ✅ Validación de inputs
2. 🔄 Análisis de esquema y código
3. 📊 Generación de trazabilidad column-level
4. 📁 Generación de trazabilidad table-level
5. 📥 Preparación de archivo Excel

⚡ **Iniciando análisis de trazabilidad...**
"""

    state.update(
        {
            "messages": [AIMessage(content=welcome_message)],
            "current_step": "lineage_analysis",
            "dialog_state": "analyzing",
            "waiting_for_response": False,
            "processing_metadata": {
                "table_name": table_name,
                "code_type": code_type,
                "show_create_table_length": len(show_create_table),
                "source_code_length": len(source_code),
            },
        }
    )

    return state


def lineage_analysis_node(state: LineageState) -> Dict[str, Any]:
    """Node for complete lineage analysis"""
    logger.info("Running lineage analysis with structured output")

    try:
        show_create_table = state.get("show_create_table", "")
        source_code = state.get("source_code", "")
        code_type = state.get("code_type", "sql")
        table_name = state.get("table_name", "Unknown Table")

        # Invoke the lineage analysis chain (returns LineageAnalysisOutput directly)
        result = lineage_analysis_chain.invoke(
            {
                "show_create_table": show_create_table,
                "source_code": source_code,
                "code_type": code_type,
                "table_name": table_name,
            }
        )

        logger.info(f"Received structured output with {len(result.TRAZABILIDAD_COLUMNA)} columns and {len(result.TRAZABILIDAD_FUENTE)} tables")

        # Return state updates (LangGraph will merge with current state)
        return {
            "lineage_result": result,
            "waiting_for_response": True,
        }

    except Exception as e:
        logger.error(f"Error in lineage analysis: {e}")
        return {
            "messages": [
                AIMessage(content=f"❌ Error en análisis de trazabilidad: {str(e)}")
            ],
            "current_step": "error",
            "error_message": str(e),
        }


def route_after_lineage_analysis(state: LineageState) -> str:
    """Route to completion after lineage analysis"""
    current_step = state.get("current_step", "")

    if current_step == "completed":
        return END
    elif current_step == "error":
        return END
    else:
        return END


# Build the graph
def build_lineage_graph():
    """Build the Lineage Guardian graph"""

    workflow = StateGraph(LineageState)

    # Add nodes
    workflow.add_node("entry_point", entry_point)
    workflow.add_node("lineage_analysis", lineage_analysis_node)
    workflow.add_node("lineage_processor", process_lineage_analysis_node)

    # Add edges
    workflow.add_edge(START, "entry_point")
    workflow.add_edge("entry_point", "lineage_analysis")
    workflow.add_edge("lineage_analysis", "lineage_processor")

    # Conditional routing after lineage analysis
    workflow.add_conditional_edges(
        "lineage_processor", route_after_lineage_analysis, [END]
    )

    return workflow.compile()


# Create the compiled graph
lineage_guardian_graph = build_lineage_graph()

logger.info("Lineage Guardian graph compiled successfully")
