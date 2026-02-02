from typing import TypedDict, List, Optional, Dict, Any
from langchain_core.messages import BaseMessage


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
