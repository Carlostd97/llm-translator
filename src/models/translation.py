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
    

class TranslationResult(BaseModel):
    """Model for translation results"""
    original_code: str = Field(description="Original SQL or PySpark code")
    complexity_evaluation: ComplexityEvaluation = Field(description="Complexity analysis")
    optimized_sql: Optional[str] = Field(None, description="Optimized SQL code (if applicable)")
    pyspark_code: str = Field(description="Final PySpark code")
    archetype_code: Optional[str] = Field(None, description="Archetype-aligned PySpark code")
    timestamp: datetime = Field(default_factory=datetime.now, description="Processing timestamp")
    processing_notes: Optional[str] = Field(None, description="Additional processing notes")


class ProcessingState(BaseModel):
    """Model for tracking processing state"""
    current_step: Literal[
        "initial", "complexity_evaluation", "sql_optimization", 
        "pyspark_translation", "archetype_alignment", "completed", "error"
    ] = Field(default="initial")
    error_message: Optional[str] = Field(None, description="Error message if processing fails")
    processing_metadata: dict = Field(default_factory=dict, description="Additional metadata")