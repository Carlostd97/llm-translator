from typing import Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime


class ComplexityEvaluation(BaseModel):
    """Model for storing SQL/PySpark complexity evaluation results"""
    sources: int = Field(description="Number of data sources (tables/files)")
    subqueries: int = Field(description="Number of subqueries or intermediate DataFrames")
    joins: int = Field(description="Number of join operations")
    aggregations: int = Field(description="Number of aggregation operations")
    complexity_level: Literal["SIMPLE", "INTERMEDIO", "COMPLEJO"] = Field(
        description="Overall complexity level"
    )
    summary: Optional[str] = Field(None, description="Brief summary of complexity analysis")
    

class TranslationRequest(BaseModel):
    """Model for translation requests"""
    file_content: str = Field(description="SQL or PySpark code content")
    file_type: Literal["sql", "py"] = Field(description="Type of file being processed")
    email: Optional[str] = Field(None, description="User email for notifications")

    # Configuration toggles
    use_expops_flow: bool = Field(default=True, description="Use ExpOps flow with campaign archetype and rejected records")
    generate_scope_doc: bool = Field(default=False, description="Generate scope traceability document (Excel)")

    # Optional inputs for scope document generation
    show_create_table: Optional[str] = Field(None, description="SHOW CREATE TABLE DDL for lineage analysis")
    table_name: Optional[str] = Field(None, description="Full table name (catalog.schema.table)")
    archetype_code_input: Optional[str] = Field(None, description="Pre-generated archetype code for lineage analysis")
    

class TranslationResult(BaseModel):
    """Model for translation results"""
    original_code: str = Field(description="Original SQL or PySpark code")
    complexity_evaluation: ComplexityEvaluation = Field(description="Complexity analysis")
    optimized_sql: Optional[str] = Field(None, description="Optimized SQL code (if applicable)")
    pyspark_code: str = Field(description="Final PySpark code")
    archetype_code: Optional[str] = Field(None, description="Archetype-aligned PySpark code")
    timestamp: datetime = Field(default_factory=datetime.now, description="Processing timestamp")
    processing_notes: Optional[str] = Field(None, description="Additional processing notes")

    # Lineage analysis results (optional)
    lineage_excel_data: Optional[bytes] = Field(None, description="Excel file data for scope document")
    lineage_json: Optional[dict] = Field(None, description="JSON lineage analysis results")
    column_lineage: Optional[list] = Field(None, description="Column-level lineage traceability")
    table_lineage: Optional[list] = Field(None, description="Table-level lineage traceability")


class ProcessingState(BaseModel):
    """Model for tracking processing state"""
    current_step: Literal[
        "initial", "complexity_evaluation", "sql_optimization", 
        "pyspark_translation", "archetype_alignment", "completed", "error"
    ] = Field(default="initial")
    error_message: Optional[str] = Field(None, description="Error message if processing fails")
    processing_metadata: dict = Field(default_factory=dict, description="Additional metadata")