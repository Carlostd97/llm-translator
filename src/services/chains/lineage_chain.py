"""Lineage Analysis Chain with embedded system prompt and examples"""
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from services.tools.lineage_analyzer import LineageAnalyzerTool


def load_reference_file(filename: str) -> str:
    """Load reference file content and escape curly braces for prompt template"""
    try:
        # Updated path to new location
        from pathlib import Path
        base_dir = Path(__file__).resolve().parent.parent  # services/
        file_path = base_dir / "inputs" / "lineage" / filename
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            # Escape curly braces for LangChain prompt template
            # Replace { with {{ and } with }} so they are treated as literals
            content = content.replace("{", "{{").replace("}", "}}")
            return content
    except Exception as e:
        logger.error(f"Error loading {filename}: {e}")
        return ""


# Load all reference files
SYSTEM_PROMPT = load_reference_file("system_prompt_trazabilidad.txt")
EXAMPLE_SHOW_CREATE = load_reference_file("ejemplo_showcreatetable.txt")
EXAMPLE_SPARK_SQL = load_reference_file("ejemplo_script_sparksql.txt")
EXAMPLE_PYSPARK = load_reference_file("ejemplo_script_pyspark.txt")
EXAMPLE_COLUMN_LINEAGE = load_reference_file("json_trazabilidad_columna.txt")
EXAMPLE_TABLE_LINEAGE = load_reference_file("json_trazabilidad_fuente.txt")


def create_lineage_analysis_chain():
    """
    Create the lineage analysis chain with embedded system prompt and examples.

    Returns:
        Configured chain for lineage analysis
    """
    logger.info("Creating lineage analysis chain")

    # Initialize model with GPT-4o
    model = ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    # Use structured output to enforce the schema (more reliable than tools)
    from services.tools.lineage_analyzer import LineageAnalysisOutput
    model_with_structured_output = model.with_structured_output(
        LineageAnalysisOutput,
        method="json_schema",
        strict=True,
    )

    # Build the examples section as a plain string (no f-string template)
    examples_section = """
====================================
EJEMPLOS DE REFERENCIA
====================================

A continuación se presentan ejemplos de referencia que debes usar EXCLUSIVAMENTE como guía de profundidad,
estructura y estilo. NO asumas que las tablas o columnas de estos ejemplos son las mismas del caso actual.

**EJEMPLO DE SHOW CREATE TABLE:**
""" + EXAMPLE_SHOW_CREATE + """

**EJEMPLO DE SCRIPT SPARK SQL:**
""" + EXAMPLE_SPARK_SQL + """

**EJEMPLO DE SCRIPT PYSPARK:**
""" + EXAMPLE_PYSPARK + """

**EJEMPLO DE TRAZABILIDAD DE COLUMNAS (JSON):**
""" + EXAMPLE_COLUMN_LINEAGE + """

**EJEMPLO DE TRAZABILIDAD DE FUENTES (JSON):**
""" + EXAMPLE_TABLE_LINEAGE + """

====================================
IMPORTANTE:
- Usa estos ejemplos solo como referencia de formato y nivel de detalle
- NO mezcles datos de los ejemplos con el caso actual
- El análisis debe ser del input ACTUAL del usuario
====================================
"""

    # Combine system prompt with examples as a single resolved string
    full_system_prompt = SYSTEM_PROMPT + "\n\n" + examples_section

    # Create prompt template with only the user input as template variables
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", full_system_prompt),
            (
                "human",
                """Analiza la siguiente tabla y su código fuente para generar la trazabilidad completa:

**NOMBRE DE LA TABLA:**
{table_name}

**SHOW CREATE TABLE:**
{show_create_table}

**TIPO DE CÓDIGO:**
{code_type}

**CÓDIGO FUENTE:**
{source_code}

IMPORTANTE: Debes generar AMBAS trazabilidades de forma OBLIGATORIA:
1. TRAZABILIDAD_COLUMNA: Mapea CADA columna del SHOW CREATE TABLE a sus orígenes (NUNCA puede estar vacía si hay columnas en el esquema)
2. TRAZABILIDAD_FUENTE: Identifica TODAS las tablas fuente físicas

Si el SHOW CREATE TABLE contiene columnas, DEBES analizar TODAS las columnas y generar sus trazabilidades.
NO omitas la trazabilidad de columnas. Es el requisito más crítico.

Sigue el formato y estructura exacta de los ejemplos de referencia.""",
            ),
        ]
    )

    # Chain: prompt -> model with structured output (enforces schema)
    chain = prompt | model_with_structured_output

    logger.info("Lineage analysis chain created successfully with GPT-4o and structured output")
    return chain
