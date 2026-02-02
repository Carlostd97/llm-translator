from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class LineageRequest(BaseModel):
    """Request model for lineage analysis"""

    show_create_table: str = Field(
        ..., description="SHOW CREATE TABLE output of the target table"
    )
    source_code: str = Field(
        ..., description="Source code that generates the table (SQL or PySpark)"
    )
    code_type: str = Field(
        ..., description="Type of source code: 'sql' or 'pyspark'"
    )
    table_name: Optional[str] = Field(
        None, description="Full table name (catalog.schema.table)"
    )


class ColumnLineage(BaseModel):
    """Column-level lineage entry"""

    Tabla_Final: str
    Columna_Final: str
    Tablas_Fuente: List[str]
    Campos_Fuente: str
    Expresion_de_Transformacion: str
    Tipo_de_Transformacion: str
    Joins_y_Filtros: str
    Riesgos: str
    Notas: str


class TableLineage(BaseModel):
    """Table-level lineage entry"""

    Tabla_Fuente: str
    Alias: List[str]
    Tipo_de_Participacion: str
    Filtros: str
    Advertencias: str


class LineageAnalysis(BaseModel):
    """Complete lineage analysis output"""

    TRAZABILIDAD_COLUMNA: List[ColumnLineage]
    TRAZABILIDAD_FUENTE: List[TableLineage]


class LineageResponse(BaseModel):
    """Response model for lineage analysis"""

    analysis: LineageAnalysis
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Processing metadata"
    )
    error: Optional[str] = Field(None, description="Error message if any")
