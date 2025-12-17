# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SQL to PySpark Translator is a production-ready LangGraph-based Streamlit application that provides automated SQL complexity analysis, optimization, and PySpark translation services. The system replicates and enhances the functionality of an existing n8n workflow, bringing it into a modern, containerized, user-friendly web interface with updated prompts and unified OpenAI GPT-4o-mini model usage across all AI agents.

## Architecture

The project is built around a LangGraph state machine that orchestrates four main AI agents in a streamlined workflow:

### 1. Core Components

- **Streamlit Web App**: `src/app.py` - Interactive web interface with file upload, real-time processing, and download
- **LangGraph State Machine** (`src/services/graphs/translation_graph.py`) - 9-node workflow orchestrating the translation pipeline
- **Models** (`src/models/`) - Pydantic models for requests, responses, and state management
- **Services** (`src/services/`) - Business logic including AI chains, tools, and state processing
- **Utilities** (`src/utils/`) - Graph utilities and shared components
- **Docker Infrastructure** - Complete containerization with docker-compose

### 2. AI Agent Pipeline (Simplified)

The system processes files through four sequential agents with a direct chain → processor pattern:

#### Complexity Evaluator Agent
- **Location**: `src/services/tools/complexity_evaluator.py` & `src/services/chains/complexity_chain.py`
- **Purpose**: Analyzes SQL/PySpark code complexity using standardized metrics
- **Model**: OpenAI GPT-4o-mini
- **Output**: JSON with sources, subqueries, joins, aggregations, and complexity level (SIMPLE/INTERMEDIO/COMPLEJO)
- **Flow**: complexity_evaluation → complexity_processor (direct)

#### SQL Optimizer Agent  
- **Location**: `src/services/tools/sql_optimizer.py` & `src/services/chains/sql_optimization_chain.py`
- **Purpose**: Optimizes SQL queries for Databricks using corporate best practices
- **Model**: OpenAI GPT-4o-mini
- **Features**: CTEs, predicate pushdown, DISTINCT to GROUP BY conversion, JOIN optimization
- **Only runs for .sql files**
- **Flow**: sql_optimization → sql_optimization_processor (direct)

#### PySpark Translator Agent
- **Location**: `src/services/tools/pyspark_translator.py` & `src/services/chains/pyspark_translation_chain.py`
- **Purpose**: Converts SQL to PySpark or refactors existing PySpark code
- **Model**: OpenAI GPT-4o-mini
- **Features**: Corporate standards compliance, DataFrame API optimization, best practices enforcement
- **Flow**: pyspark_translation → pyspark_translation_processor (direct)

#### Archetype Alignment Agent
- **Location**: `src/services/tools/archetype_aligner.py` & `src/services/chains/archetype_alignment_chain.py`
- **Purpose**: Aligns PySpark code to corporate archetype class structure and patterns
- **Model**: OpenAI GPT-4o-mini
- **Features**: Corporate archetype compliance, class-based structure, proper Reader/Writer pattern
- **Flow**: archetype_alignment → archetype_alignment_processor (direct)

## Graph Architecture

The current workflow consists of 9 nodes processing files through four AI agents:

```
START → entry_point → complexity_evaluation → complexity_processor
                                                ↓
         archetype_alignment ← pyspark_translation ← sql_optimization (only .sql files)
                ↓                      ↓                      ↓
    archetype_alignment_processor  pyspark_translation_processor  sql_optimization_processor
                ↓
               END
```

### Key Optimizations Applied:
- **Removed**: `create_tool_node_with_fallback` intermediate nodes
- **Direct Pattern**: Chain nodes invoke tools directly, processor nodes extract results with `get_last_tool_id_and_args()`
- **Cleaner Flow**: Each agent follows Chain → Processor pattern without redundant steps
- **Four-Agent Pipeline**: Added archetype alignment as final step to ensure corporate compliance

## Common Development Commands

### 🐳 Docker Development (Recommended)

```bash
# Complete setup with Docker
cp .env.template .env  # Configure your API keys first
docker-compose up --build

# Development commands
docker-compose up -d          # Run in background
docker-compose logs -f        # View logs
docker-compose down           # Stop services
docker-compose build --no-cache  # Rebuild from scratch

# Access running container
docker-compose exec sql-to-pyspark-translator bash
```

### 💻 Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (required)
export OPENAI_API_KEY="your-openai-key"
# export GOOGLE_API_KEY="your-google-key"  # No longer needed - all agents use OpenAI

# Run Streamlit app
cd src
streamlit run app.py
```

### 🌐 Access Points
- **Streamlit App**: http://localhost:8501
- **Health Check**: http://localhost:8501/_stcore/health

## Key Technical Details

### Environment Configuration
- **Required Variables**: `OPENAI_API_KEY` (all AI agents now use OpenAI GPT-4o-mini)
- **Configuration Files**: `.env` (runtime), `.env.template` (template)
- **Docker Integration**: Environment variables passed through docker-compose
- **Streamlit Config**: Automated server configuration for containerization

### State Management
- **State Type**: `TranslationState` - TypedDict managing conversation flow and processing results
- **Flow States**: initial → complexity_analysis → sql_optimization → pyspark_translation
- **Message History**: LangChain messages for conversation continuity and user display

### Processing Pipeline
1. **Entry Point** - Validates file and initializes state with welcome message
2. **Complexity Evaluation** - Chain invokes tool directly, processor extracts and formats results
3. **SQL Optimization** - Applies Databricks best practices (SQL files only), direct chain → processor
4. **PySpark Translation** - Converts/refactors to corporate PySpark standards, direct chain → processor
5. **Archetype Alignment** - Aligns code to corporate archetype class structure, direct chain → processor
6. **Result Formatting** - Packages final results with complexity metadata for download

### Streamlit Integration Features
- **File Upload**: Built-in file uploader with .sql/.py validation and drag-drop
- **Real-time Progress**: Progress bars and status messages during processing
- **Results Display**: Formatted markdown with syntax highlighting and collapsible sections
- **Download**: Direct .py file download with timestamp and complexity evaluation header
- **Error Handling**: User-friendly error messages with troubleshooting hints
- **Session Management**: State persistence across file uploads

### Docker Infrastructure
- **Multi-stage Build**: Optimized Dockerfile with security best practices
- **Health Checks**: Built-in health monitoring for container orchestration
- **Volume Management**: Optional development volumes for live code editing
- **Network Isolation**: Dedicated Docker network for service communication
- **Non-root User**: Security hardened container with dedicated app user

### Tool Integration Pattern (Simplified)
Following the optimized pattern without redundant tool nodes:

```python
# 1. Chain Node - Invokes tool directly
def chain_node(state: TranslationState) -> Dict[str, Any]:
    result = chain.invoke(input_data)  # Returns AIMessage with tool_calls
    current_messages = state.get("messages", [])
    current_messages.append(result)
    state.update({"messages": current_messages, "waiting_for_response": True})
    return state

# 2. Processor Node - Extracts and processes directly
def processor_node(state: TranslationState) -> Dict[str, Any]:
    tool_call_id, tool_data = get_last_tool_id_and_args(state)
    state = add_tool_message_to_state(state, tool_call_id, "Success message")
    formatted_message = format_results_to_message(tool_data)
    current_messages = state.get("messages", [])
    current_messages.append(AIMessage(content=formatted_message))
    state.update({
        "messages": current_messages,
        "result_field": processed_data,
        "current_step": "next_step"
    })
    return state
```

### Corporate Standards Integration

#### PySpark Rules Enforcement
- Use `spark.read.table()` with proper `catalog_lhcl_prod_bcp.` prefixes
- Avoid `withColumn()`, use `select()` with `alias()`
- Replace `DISTINCT()` with `dropDuplicates(subset=[])`
- Implement `get_max_codmes()` pattern for dynamic periods
- Use `broadcast()` for small table joins
- Early filtering with `filter()` and `where()`
- Function-based organization with `insertInto()` for data persistence

#### SQL Optimization Rules
- Mandatory CTEs for modularization and predicate pushdown
- Predicate pushdown to table level (no WHERE after JOIN)
- DISTINCT → GROUP BY conversion (non-negotiable)
- UNION → UNION ALL where applicable
- JOIN reordering (INNER first, then LEFT/RIGHT)
- Explicit column selection (no SELECT *)

#### Corporate Archetype Standards
- Class-based structure: `class Transformation(BaseTransformer, Joins):`
- Mandatory constructor pattern with Reader/Writer initialization
- Orchestration method: `transformer()` for workflow coordination
- Dynamic date/period parameters (no hard-coded values)
- Schema and catalog parameterization from `_reader.config.local_parameters`
- Method-based data access: `get_*_df()` functions for each table
- Early filtering with maximum period calculations
- Single read per table with derived variants
- Corporate utility methods: `self._util.logger_info()` for logging

## File Structure

```
llm-translate-sql-pyspark-agent/
├── src/
│   ├── app.py                     # Streamlit web application
│   ├── models/
│   │   └── translation.py         # Pydantic models and validation
│   ├── services/
│   │   ├── states.py              # LangGraph state definition
│   │   ├── chains/                # AI chain definitions (4 agents)
│   │   │   ├── complexity_chain.py
│   │   │   ├── sql_optimization_chain.py
│   │   │   ├── pyspark_translation_chain.py
│   │   │   └── archetype_alignment_chain.py
│   │   ├── tools/                 # Tool implementations and processors
│   │   │   ├── complexity_evaluator.py
│   │   │   ├── sql_optimizer.py
│   │   │   ├── pyspark_translator.py
│   │   │   └── archetype_aligner.py
│   │   └── graphs/                # LangGraph workflow
│   │       └── translation_graph.py
│   └── utils/                     # Utilities and graph helpers
│       ├── global_graph.py
│       └── graph_utils.py
├── new_files/                     # Updated n8n workflow prompts and styling
├── agente_experimentation_ops/    # Original n8n workflow reference
├── my-english-teacher/            # Reference architecture patterns
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Container definition
├── docker-compose.yml             # Service orchestration
├── .env.template                  # Environment configuration template
├── .env                          # Runtime environment variables
├── .dockerignore                  # Docker build exclusions
├── sample_query.sql               # Test file for demonstrations
├── README.md                      # User documentation
├── CLAUDE.md                     # This technical documentation
└── GRAPH_FLOW.md                 # Graph architecture documentation
```

## Development Workflow

### 1. Local Development
```bash
# Start with Docker (recommended)
cp .env.template .env  # Add your API keys
docker-compose up --build

# Or local development
pip install -r requirements.txt
cd src && streamlit run app.py
```

### 2. Making Changes
- **Adding New Features**: Follow the simplified Chain → Processor pattern
- **Modifying Agents**: Update corresponding chain and tool files
- **Testing**: Use Streamlit interface with `sample_query.sql`
- **Debugging**: Check Docker logs with `docker-compose logs -f`

### 3. Graph Modifications
- Graph architecture in `src/services/graphs/translation_graph.py`
- Follow the optimized pattern: remove redundant tool nodes
- Use `get_last_tool_id_and_args()` and `add_tool_message_to_state()` utilities
- Reference `GRAPH_FLOW.md` for architectural decisions

## User Workflow

### Complete User Experience
1. **Access**: Open http://localhost:8501 (Docker) or start locally
2. **Upload**: Select .sql or .py file (drag & drop supported)
3. **Optional**: Enter email for notifications tracking
4. **Process**: Click "🚀 Procesar Archivo" button
5. **Monitor**: Real-time progress bars and formatted step-by-step results
6. **Review**: See complexity analysis, optimization notes, and final code
7. **Download**: Click "📥 Descargar archivo .py" to get final file with metadata

### Output File Format
```python
"""
Complexity Evaluation:
{'sources': 2, 'subqueries': 1, 'joins': 3, 'aggregations': 1, 'complexity_level': 'SIMPLE', 'summary': '...'}
"""

# Generated PySpark code following corporate standards
from pyspark.sql import functions as F

def get_max_codmes(table_path, period_col):
    return spark.read.table(table_path).select(F.max(period_col)).first()[0]

# ... optimized PySpark implementation
```

## Troubleshooting

### Common Issues
1. **Missing API Key**: App shows configuration error if `OPENAI_API_KEY` is missing
2. **Docker Issues**: Check logs with `docker-compose logs -f`
3. **Dependency Conflicts**: Use `langchain-core>=0.1.8` to resolve LangChain version conflicts
4. **File Upload Errors**: Verify file type (.sql/.py) and content validity
5. **Processing Failures**: Check container logs for detailed error messages
6. **Port Conflicts**: Ensure port 8501 is available

### Docker Troubleshooting
```bash
# Rebuild everything fresh
docker-compose down
docker-compose build --no-cache
docker-compose up

# Check container status
docker-compose ps

# Access container for debugging
docker-compose exec sql-to-pyspark-translator bash
```

### Environment Setup
- Ensure `.env` file exists with valid `OPENAI_API_KEY`
- Verify Docker and docker-compose are installed
- Check firewall/network settings for port 8501
- If dependency conflicts occur, ensure `langchain-core>=0.1.8` in requirements.txt

## Integration Points

- **File Processing**: Streamlit file_uploader with comprehensive validation
- **Real-time Updates**: Progress tracking and status messaging
- **Result Visualization**: Markdown formatting with syntax highlighting
- **Download Management**: Browser downloads with proper MIME types and naming
- **Error Recovery**: Graceful error handling with user guidance
- **Container Health**: Built-in health checks and restart policies
- **Logging**: Structured logging with configurable levels

## Important Files for Development

- `src/app.py` - Main Streamlit application with UI logic and processing orchestration
- `src/services/graphs/translation_graph.py` - 9-node workflow with 4 AI agents
- `src/services/chains/*.py` - AI agent prompts, model configurations, and tool bindings (4 agents)
- `src/services/tools/*.py` - Tool implementations and result formatting functions (4 tools)
- `src/models/translation.py` - Pydantic models and validation schemas
- `docker-compose.yml` - Service definition and orchestration
- `Dockerfile` - Container build configuration with security hardening
- `.env` - Runtime configuration (keep secure, not in version control)
- `GRAPH_FLOW.md` - Architectural documentation for graph optimizations