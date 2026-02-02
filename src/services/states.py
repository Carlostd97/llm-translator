from typing import Annotated, TypedDict, Literal, Optional, Dict, Any, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class TranslationState(TypedDict):
    """State management for the SQL to PySpark translation graph"""

    # Message history for conversation
    messages: Annotated[list[BaseMessage], add_messages]

    # File processing
    file_content: str
    file_type: Literal["sql", "py"]
    user_email: Optional[str]

    # Processing stages
    current_step: Literal[
        "initial",
        "complexity_evaluation",
        "sql_optimization",
        "pyspark_translation",
        "archetype_alignment",
        "completed",
        "error",
    ]

    # Results from each stage
    complexity_evaluation: Optional[Dict[str, Any]]
    optimized_sql: Optional[str]
    pyspark_code: Optional[str]
    archetype_code: Optional[str]

    # Structured outputs from AI agents (Pydantic models)
    complexity_structured_output: Optional[Any]
    sql_structured_output: Optional[Any]
    pyspark_structured_output: Optional[Any]
    archetype_structured_output: Optional[Any]

    # Control flow
    dialog_state: Literal[
        "initial", "complexity_analysis", "sql_optimization", "pyspark_translation", "archetype_alignment"
    ]
    waiting_for_response: bool

    # Error handling
    error_message: Optional[str]
    processing_metadata: Dict[str, Any]

    # Lineage analysis results (optional)
    lineage_excel_data: Optional[bytes]
    lineage_json: Optional[Dict[str, Any]]
    column_lineage: Optional[List[Dict[str, Any]]]
    table_lineage: Optional[List[Dict[str, Any]]]

    # Output formatting
    final_result: Optional[Dict[str, Any]]


class LineageState(TypedDict):
    """State for lineage analysis workflow"""

    # Input data
    show_create_table: str
    source_code: str
    code_type: str  # 'sql' or 'pyspark'
    table_name: Optional[str]

    # Conversation history
    messages: List[BaseMessage]

    # Processing state
    current_step: str
    dialog_state: str
    waiting_for_response: bool

    # Analysis results
    schema_analysis: Optional[Dict[str, Any]]
    code_analysis: Optional[Dict[str, Any]]
    column_lineage: Optional[List[Dict[str, Any]]]
    table_lineage: Optional[List[Dict[str, Any]]]
    lineage_json: Optional[Dict[str, Any]]
    lineage_result: Optional[Any]  # Structured output from LLM

    # Error handling
    error_message: Optional[str]

    # Metadata
    processing_metadata: Dict[str, Any]
    final_result: Optional[Dict[str, Any]]
