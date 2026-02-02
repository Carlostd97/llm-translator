"""Lineage Analyzer Tool with structured output"""
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from langchain_core.tools import tool
from langchain_core.messages import AIMessage
from loguru import logger
import json

from utils.graph_utils import get_last_tool_id_and_args, add_tool_message_to_state


class ColumnLineageEntry(BaseModel):
    """Column-level lineage entry"""

    Tabla_Final: str = Field(
        ...,
        alias="Tabla Final",
        description="Full name of the target table"
    )
    Columna_Final: str = Field(
        ...,
        alias="Columna Final",
        description="Final column name"
    )
    Tablas_Fuente: List[str] = Field(
        ...,
        alias="Tabla(s) Fuente",
        description="List of source physical tables"
    )
    Campos_Fuente: str = Field(
        ...,
        alias="Campo(s) Fuente",
        description="Source fields (alias.column format)"
    )
    Expresion_de_Transformacion: str = Field(
        ...,
        alias="Expresión de Transformación",
        description="Complete transformation expression without summarization"
    )
    Tipo_de_Transformacion: str = Field(
        ...,
        alias="Tipo de Transformación",
        description="Type of transformation (direct, CASE WHEN, aggregation, etc.)"
    )
    Joins_y_Filtros: str = Field(
        ...,
        alias="Joins y Filtros",
        description="Relevant JOINs and filters affecting this column"
    )
    Riesgos: str = Field(
        ...,
        description="Risks, ambiguities, or warnings about this column"
    )
    Notas: str = Field(
        default="",
        description="Additional notes"
    )

    class Config:
        populate_by_name = True  # Allow using both alias and field name


class TableLineageEntry(BaseModel):
    """Table-level lineage entry"""

    Tabla_Fuente: str = Field(
        ...,
        alias="Tabla Fuente",
        description="Full name of physical source table"
    )
    Alias: List[str] = Field(
        ...,
        description="List of aliases used for this table"
    )
    Tipo_de_Participacion: str = Field(
        ...,
        alias="Tipo de Participación",
        description="Type of participation (FROM, INNER JOIN, LEFT JOIN, etc.)"
    )
    Filtros: str = Field(
        ...,
        description="Direct WHERE/filter and ON conditions"
    )
    Advertencias: str = Field(
        ...,
        description="Warnings about complex joins, inherited filters, etc."
    )

    class Config:
        populate_by_name = True  # Allow using both alias and field name


class LineageAnalysisOutput(BaseModel):
    """Complete lineage analysis with column and table level traceability"""

    TRAZABILIDAD_COLUMNA: List[ColumnLineageEntry] = Field(
        ..., description="Column-level lineage entries"
    )
    TRAZABILIDAD_FUENTE: List[TableLineageEntry] = Field(
        ..., description="Table-level lineage entries"
    )


@tool(args_schema=LineageAnalysisOutput)
def LineageAnalyzerTool(lineage_analysis: LineageAnalysisOutput) -> str:
    """
    Analyzes data lineage at column and table level for Spark SQL and PySpark code.

    This tool performs comprehensive traceability analysis mapping:
    - Each final column to its source tables and columns
    - Each source table with its participation type and filters

    IMPORTANT: You MUST provide BOTH TRAZABILIDAD_COLUMNA and TRAZABILIDAD_FUENTE.
    Both are required fields. Do not skip column-level lineage.

    Args:
        lineage_analysis: Complete lineage analysis with both column and table level data

    Returns:
        JSON string with complete lineage analysis
    """
    logger.info("Executing LineageAnalyzerTool")

    column_entries = lineage_analysis.TRAZABILIDAD_COLUMNA
    table_entries = lineage_analysis.TRAZABILIDAD_FUENTE

    logger.info(
        f"Received {len(column_entries)} column entries and {len(table_entries)} table entries"
    )

    result = {
        "TRAZABILIDAD_COLUMNA": [entry.model_dump(by_alias=False) for entry in column_entries],
        "TRAZABILIDAD_FUENTE": [entry.model_dump(by_alias=False) for entry in table_entries],
    }

    return json.dumps(result, ensure_ascii=False, indent=2)


def process_lineage_analysis_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process the lineage analysis results from structured output.

    Args:
        state: Current state dictionary

    Returns:
        Updated state with processed lineage analysis
    """
    logger.info("Processing lineage analysis results from structured output")

    # Extract structured result from state
    lineage_result = state.get("lineage_result")

    if not lineage_result:
        logger.error("No lineage result found in state")
        state["error_message"] = "Failed to extract lineage analysis results"
        state["current_step"] = "error"
        return state

    # Convert Pydantic models to dicts with proper field names
    column_lineage = [
        entry.model_dump(by_alias=False)
        for entry in lineage_result.TRAZABILIDAD_COLUMNA
    ]
    table_lineage = [
        entry.model_dump(by_alias=False)
        for entry in lineage_result.TRAZABILIDAD_FUENTE
    ]

    logger.info(f"Extracted {len(column_lineage)} column lineage entries")
    logger.info(f"Extracted {len(table_lineage)} table lineage entries")

    # Format results for display
    formatted_message = f"""✅ **Análisis de Trazabilidad Completado**

📊 **Resumen:**
- **Columnas analizadas:** {len(column_lineage)}
- **Tablas fuente identificadas:** {len(table_lineage)}

🔍 **Trazabilidad de Columnas:**
{len(column_lineage)} columnas finales mapeadas a sus orígenes

📁 **Trazabilidad de Fuentes:**
{len(table_lineage)} tablas físicas con sus tipos de participación y filtros

✨ **Resultado disponible para descarga en formato Excel**
"""

    # Add formatted message to state
    current_messages = state.get("messages", [])
    current_messages.append(AIMessage(content=formatted_message))

    # Update state with results
    state.update(
        {
            "messages": current_messages,
            "column_lineage": column_lineage,
            "table_lineage": table_lineage,
            "lineage_json": {"TRAZABILIDAD_COLUMNA": column_lineage, "TRAZABILIDAD_FUENTE": table_lineage},
            "current_step": "completed",
            "dialog_state": "completed",
            "waiting_for_response": False,
            "final_result": {
                "TRAZABILIDAD_COLUMNA": column_lineage,
                "TRAZABILIDAD_FUENTE": table_lineage,
            },
        }
    )

    logger.info("Lineage analysis processing completed")
    return state
