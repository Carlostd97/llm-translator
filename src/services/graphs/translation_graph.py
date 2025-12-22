from langgraph.graph import StateGraph, END, START
from langchain_core.messages import AIMessage
from loguru import logger
from typing import Dict, Any

from services.states import TranslationState
from services.chains.complexity_chain import create_complexity_evaluation_chain
from services.chains.sql_optimization_chain import create_sql_optimization_chain
from services.chains.pyspark_translation_chain import create_pyspark_translation_chain
from services.chains.archetype_alignment_chain import create_archetype_alignment_chain
from services.tools.complexity_evaluator import process_complexity_evaluation_node
from services.tools.sql_optimizer import process_sql_optimization_node
from services.tools.pyspark_translator import process_pyspark_translation_node
from services.tools.archetype_aligner import process_archetype_alignment_node

# Create chains
complexity_chain = create_complexity_evaluation_chain()
sql_optimization_chain = create_sql_optimization_chain()
pyspark_translation_chain = create_pyspark_translation_chain()
archetype_alignment_chain = create_archetype_alignment_chain()



def entry_point(state: TranslationState) -> Dict[str, Any]:
    """Entry point for the translation process"""
    logger.info("Starting SQL to PySpark translation process")

    file_content = state.get("file_content", "")
    file_type = state.get("file_type", "sql")

    if not file_content.strip():
        return {
            "messages": [
                AIMessage(
                    content="❌ Error: No se proporcionó contenido de archivo para procesar."
                )
            ],
            "current_step": "error",
            "error_message": "No file content provided",
        }

    welcome_message = f"""🚀 **Iniciando procesamiento de código {file_type.upper()}**

📁 **Archivo recibido:** {len(file_content)} caracteres
🔄 **Flujo de procesamiento:**
1. 📊 Evaluación de complejidad
2. {'🔧 Optimización SQL' if file_type == 'sql' else ''}
3. ⚡ Traducción/Refactorización PySpark
4. 🏗️ Alineación al arquetipo corporativo

🔍 **Iniciando análisis de complejidad...**"""

    return {
        "messages": [AIMessage(content=welcome_message)],
        "current_step": "complexity_evaluation_n",
        "dialog_state": "complexity_analysis",
        "waiting_for_response": False,
    }


def complexity_evaluation_node(state: TranslationState) -> Dict[str, Any]:
    """Node for complexity evaluation with structured output"""
    logger.info("Running complexity evaluation")

    try:
        file_content = state.get("file_content", "")
        file_type = state.get("file_type", "sql")

        # Invoke the complexity evaluation chain (returns Pydantic object)
        result = complexity_chain.invoke(
            {"code_type": file_type, "code_content": file_content}
        )
        logger.info(f"Complexity Evaluation result: {result}")

        # Return dictionary with updated fields for LangGraph to merge
        return {
            "complexity_structured_output": result,
            "waiting_for_response": True
        }

    except Exception as e:
        logger.exception(f"Error in complexity evaluation: {e}")
        logger.error(f"Error in complexity evaluation: {e}")
        return {
            "messages": [
                AIMessage(content=f"❌ Error en evaluación de complejidad: {str(e)}")
            ],
            "current_step": "error",
            "error_message": str(e),
        }


def sql_optimization_node(state: TranslationState) -> Dict[str, Any]:
    """Node for SQL optimization with structured output"""
    logger.info("Running SQL optimization")

    try:
        # Use optimized SQL if available, otherwise original content
        sql_content = state.get("optimized_sql") or state.get("file_content", "")

        # Invoke the SQL optimization chain (returns Pydantic object)
        result = sql_optimization_chain.invoke({"sql_content": sql_content})
        logger.info(f"SQL optimization result: {result}")

        # Return dictionary with updated fields for LangGraph to merge
        return {
            "sql_structured_output": result,
            "waiting_for_response": True
        }

    except Exception as e:
        logger.error(f"Error in SQL optimization: {e}")
        return {
            "messages": [AIMessage(content=f"❌ Error en optimización SQL: {str(e)}")],
            "current_step": "error",
            "error_message": str(e),
        }


def pyspark_translation_node(state: TranslationState) -> Dict[str, Any]:
    """Node for PySpark translation with structured output"""
    logger.info("Running PySpark translation")

    try:
        file_type = state.get("file_type", "sql")

        # Determine what content to translate
        if file_type == "sql":
            # Use optimized SQL if available, otherwise original
            code_content = state.get("optimized_sql") or state.get("file_content", "")
        else:
            # For .py files, use original content for refactoring
            code_content = state.get("file_content", "")

        # Invoke the PySpark translation chain (returns Pydantic object)
        result = pyspark_translation_chain.invoke(
            {"code_type": file_type, "code_content": code_content}
        )
        logger.info(f"PySpark translation result: {result}")

        # Return dictionary with updated fields for LangGraph to merge
        return {
            "pyspark_structured_output": result,
            "waiting_for_response": True
        }

    except Exception as e:
        logger.error(f"Error in PySpark translation: {e}")
        return {
            "messages": [
                AIMessage(content=f"❌ Error en traducción PySpark: {str(e)}")
            ],
            "current_step": "error",
            "error_message": str(e),
        }


def archetype_alignment_node(state: TranslationState) -> Dict[str, Any]:
    """Node for archetype alignment with structured output"""
    logger.info("Running archetype alignment")

    try:
        # Get the PySpark code from state
        pyspark_code = state.get("pyspark_code", "")

        # Invoke the archetype alignment chain (returns Pydantic object)
        result = archetype_alignment_chain.invoke({"pyspark_code": pyspark_code})
        logger.info(f"Archetype alignment result: {result}")

        # Return dictionary with updated fields for LangGraph to merge
        return {
            "archetype_structured_output": result,
            "waiting_for_response": True
        }

    except Exception as e:
        logger.error(f"Error in archetype alignment: {e}")
        return {
            "messages": [
                AIMessage(content=f"❌ Error en alineación al arquetipo: {str(e)}")
            ],
            "current_step": "error",
            "error_message": str(e),
        }


def route_after_complexity(state: TranslationState) -> str:
    """Route to next step after complexity evaluation"""
    current_step = state.get("current_step", "")
    file_type = state.get("file_type", "sql")

    if current_step == "sql_optimization" and file_type == "sql":
        return "sql_optimization"
    elif current_step == "pyspark_translation":
        return "pyspark_translation"
    else:
        return END


def route_after_sql_optimization(state: TranslationState) -> str:
    """Route to next step after SQL optimization"""
    current_step = state.get("current_step", "")

    if current_step == "pyspark_translation":
        return "pyspark_translation"
    else:
        return END


def route_after_pyspark_translation(state: TranslationState) -> str:
    """Route to archetype alignment after PySpark translation"""
    current_step = state.get("current_step", "")

    if current_step == "archetype_alignment":
        return "archetype_alignment"
    else:
        return END


def route_after_archetype_alignment(state: TranslationState) -> str:
    """Route to completion after archetype alignment"""
    current_step = state.get("current_step", "")

    if current_step == "completed":
        return END
    else:
        return END


# Build the graph
def build_translation_graph():
    """Build the main translation graph"""

    workflow = StateGraph(TranslationState)

    # Add nodes
    workflow.add_node("entry_point", entry_point)
    workflow.add_node("complexity_evaluation_n", complexity_evaluation_node)
    workflow.add_node("complexity_processor", process_complexity_evaluation_node)
    workflow.add_node("sql_optimization", sql_optimization_node)
    workflow.add_node("sql_optimization_processor", process_sql_optimization_node)
    workflow.add_node("pyspark_translation", pyspark_translation_node)
    workflow.add_node("pyspark_translation_processor", process_pyspark_translation_node)
    workflow.add_node("archetype_alignment", archetype_alignment_node)
    workflow.add_node("archetype_alignment_processor", process_archetype_alignment_node)

    # Add edges
    workflow.add_edge(START, "entry_point")
    workflow.add_edge("entry_point", "complexity_evaluation_n")
    workflow.add_edge("complexity_evaluation_n", "complexity_processor")

    # Conditional routing after complexity evaluation
    workflow.add_conditional_edges(
        "complexity_processor",
        route_after_complexity,
        ["sql_optimization", "pyspark_translation", END],
    )

    # SQL optimization flow
    workflow.add_edge("sql_optimization", "sql_optimization_processor")
    workflow.add_conditional_edges(
        "sql_optimization_processor",
        route_after_sql_optimization,
        ["pyspark_translation", END],
    )

    # PySpark translation flow
    workflow.add_edge("pyspark_translation", "pyspark_translation_processor")
    workflow.add_conditional_edges(
        "pyspark_translation_processor", route_after_pyspark_translation, ["archetype_alignment", END]
    )

    # Archetype alignment flow
    workflow.add_edge("archetype_alignment", "archetype_alignment_processor")
    workflow.add_conditional_edges(
        "archetype_alignment_processor", route_after_archetype_alignment, [END]
    )

    return workflow.compile()


# Create the compiled graph
sql_to_pyspark_graph = build_translation_graph()

logger.info("SQL to PySpark translation graph compiled successfully")
