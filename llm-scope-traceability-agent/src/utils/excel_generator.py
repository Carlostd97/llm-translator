"""Excel generator for lineage analysis results"""
import pandas as pd
from io import BytesIO
from typing import Dict, Any, List
from loguru import logger


def generate_lineage_excel(lineage_data: Dict[str, Any]) -> BytesIO:
    """
    Generate Excel file with two sheets: Column Lineage and Table Lineage

    Args:
        lineage_data: Dictionary containing TRAZABILIDAD_COLUMNA and TRAZABILIDAD_FUENTE

    Returns:
        BytesIO object containing the Excel file
    """
    logger.info("Generating lineage Excel file")

    # Extract data
    column_lineage = lineage_data.get("TRAZABILIDAD_COLUMNA", [])
    table_lineage = lineage_data.get("TRAZABILIDAD_FUENTE", [])

    # Create BytesIO object
    output = BytesIO()

    # Create Excel writer
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        # Sheet 1: Column Lineage
        if column_lineage:
            df_columns = pd.DataFrame(column_lineage)

            # Convert list columns to string for Excel compatibility
            if "Tablas_Fuente" in df_columns.columns:
                df_columns["Tablas_Fuente"] = df_columns["Tablas_Fuente"].apply(
                    lambda x: ", ".join(x) if isinstance(x, list) else str(x)
                )

            df_columns.to_excel(
                writer,
                sheet_name="Trazabilidad de Columnas",
                index=False,
            )

            # Auto-adjust column widths
            worksheet = writer.sheets["Trazabilidad de Columnas"]
            for idx, col in enumerate(df_columns.columns):
                max_length = max(
                    df_columns[col].astype(str).apply(len).max(),
                    len(str(col))
                )
                # Set column width (with a maximum of 80)
                worksheet.column_dimensions[chr(65 + idx)].width = min(max_length + 2, 80)
        else:
            # Create empty sheet with headers if no data
            logger.warning("No column lineage data - creating empty sheet")
            df_empty_columns = pd.DataFrame(columns=[
                "Tabla_Final", "Columna_Final", "Tablas_Fuente", "Campos_Fuente",
                "Expresion_de_Transformacion", "Tipo_de_Transformacion",
                "Joins_y_Filtros", "Riesgos", "Notas"
            ])
            df_empty_columns.to_excel(
                writer,
                sheet_name="Trazabilidad de Columnas",
                index=False,
            )

        # Sheet 2: Table Lineage
        if table_lineage:
            df_tables = pd.DataFrame(table_lineage)

            # Convert list columns to string for Excel compatibility
            if "Alias" in df_tables.columns:
                df_tables["Alias"] = df_tables["Alias"].apply(
                    lambda x: ", ".join(x) if isinstance(x, list) else str(x)
                )

            df_tables.to_excel(
                writer,
                sheet_name="Trazabilidad de Fuentes",
                index=False,
            )

            # Auto-adjust column widths
            worksheet = writer.sheets["Trazabilidad de Fuentes"]
            for idx, col in enumerate(df_tables.columns):
                max_length = max(
                    df_tables[col].astype(str).apply(len).max(),
                    len(str(col))
                )
                # Set column width (with a maximum of 80)
                worksheet.column_dimensions[chr(65 + idx)].width = min(max_length + 2, 80)
        else:
            # Create empty sheet with headers if no data
            logger.warning("No table lineage data - creating empty sheet")
            df_empty_tables = pd.DataFrame(columns=[
                "Tabla_Fuente", "Alias", "Tipo_de_Participacion",
                "Filtros", "Advertencias"
            ])
            df_empty_tables.to_excel(
                writer,
                sheet_name="Trazabilidad de Fuentes",
                index=False,
            )

    # Seek to beginning of stream
    output.seek(0)

    logger.info("Excel file generated successfully")
    return output


def format_lineage_for_display(lineage_data: Dict[str, Any]) -> str:
    """
    Format lineage data for display in Streamlit

    Args:
        lineage_data: Dictionary containing TRAZABILIDAD_COLUMNA and TRAZABILIDAD_FUENTE

    Returns:
        Formatted markdown string
    """
    column_lineage = lineage_data.get("TRAZABILIDAD_COLUMNA", [])
    table_lineage = lineage_data.get("TRAZABILIDAD_FUENTE", [])

    output = f"""## 📊 Resumen del Análisis

### 📋 Trazabilidad de Columnas
- **Total de columnas analizadas:** {len(column_lineage)}

### 📁 Trazabilidad de Fuentes
- **Total de tablas fuente:** {len(table_lineage)}

---

### 🔍 Vista Previa - Primeras Columnas

"""

    # Show first 3 column lineage entries
    for i, entry in enumerate(column_lineage[:3], 1):
        output += f"""
**{i}. {entry.get('Columna_Final', 'N/A')}**
- **Tabla Final:** {entry.get('Tabla_Final', 'N/A')}
- **Tablas Fuente:** {', '.join(entry.get('Tablas_Fuente', [])) if entry.get('Tablas_Fuente') else 'N/A'}
- **Tipo:** {entry.get('Tipo_de_Transformacion', 'N/A')}

"""

    if len(column_lineage) > 3:
        output += f"\n_... y {len(column_lineage) - 3} columnas más en el archivo Excel_\n"

    output += "\n---\n\n### 📁 Vista Previa - Primeras Tablas Fuente\n\n"

    # Show first 3 table lineage entries
    for i, entry in enumerate(table_lineage[:3], 1):
        output += f"""
**{i}. {entry.get('Tabla_Fuente', 'N/A')}**
- **Tipo de Participación:** {entry.get('Tipo_de_Participacion', 'N/A')}
- **Filtros:** {entry.get('Filtros', 'N/A')[:100]}{'...' if len(entry.get('Filtros', '')) > 100 else ''}

"""

    if len(table_lineage) > 3:
        output += f"\n_... y {len(table_lineage) - 3} tablas más en el archivo Excel_\n"

    return output
