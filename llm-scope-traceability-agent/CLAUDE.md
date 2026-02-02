# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Lineage Guardian** is a production-ready LangGraph-based Streamlit application that provides automated data lineage analysis for Spark SQL and PySpark pipelines. The system generates comprehensive column-level and table-level traceability mappings, packaged in an Excel file with two sheets for easy analysis.

## Architecture

The project is built around a simplified LangGraph state machine with a 3-node workflow:

### 1. Core Components

- **Streamlit Web App**: `src/app.py` - Interactive web interface with dual file upload, real-time processing, and Excel download
- **LangGraph State Machine** (`src/services/graphs/lineage_graph.py`) - Simplified 3-node workflow orchestrating the lineage analysis
- **Models** (`src/models/`) - Pydantic models for requests, responses, column lineage, and table lineage
- **Services** (`src/services/`) - Business logic including AI chains, tools, and state processing
- **Utilities** (`src/utils/`) - Graph utilities and Excel generator
- **Docker Infrastructure** - Complete containerization with docker-compose
- **Reference Files** (`reference_files/`) - Embedded system prompt and reference examples

### 2. AI Agent Pipeline (Simplified)

The system processes two inputs (SHOW CREATE TABLE + source code) through a single specialized agent:

#### Lineage Analysis Agent
- **Location**: `src/services/tools/lineage_analyzer.py` & `src/services/chains/lineage_chain.py`
- **Purpose**: Comprehensive lineage analysis at column and table level
- **Model**: OpenAI GPT-4o-mini (temperature=0)
- **Input**: SHOW CREATE TABLE schema + SQL/PySpark source code
- **Output**: Structured JSON with TRAZABILIDAD_COLUMNA and TRAZABILIDAD_FUENTE
- **Flow**: entry_point → lineage_analysis → lineage_processor → END

### 3. System Prompt Architecture

The agent uses an embedded system prompt from `reference_files/system_prompt_trazabilidad.txt` that includes:

- **Objective**: Column-level and table-level lineage traceability
- **Methodology**: Step-by-step analysis process (schema recognition, code analysis, column mapping, table identification)
- **Output Format**: Strict JSON structure with predefined fields
- **Reference Examples**: Injected via Python format strings:
  - `EXAMPLE_SHOW_CREATE`: Sample schema definition
  - `EXAMPLE_SPARK_SQL`: Sample SQL script
  - `EXAMPLE_PYSPARK`: Sample PySpark script
  - `EXAMPLE_COLUMN_LINEAGE`: Sample column-level output
  - `EXAMPLE_TABLE_LINEAGE`: Sample table-level output

## Simplified Graph Architecture

The graph has been optimized to 3 nodes following best practices:

```
START → entry_point → lineage_analysis → lineage_processor → END
```

### Key Design Decisions:
- **Single Agent**: One specialized agent handles both column and table lineage
- **Direct Pattern**: Chain invokes tool directly, processor extracts results with `get_last_tool_id_and_args()`
- **Structured Output**: Tool uses Pydantic schemas to guarantee format
- **Embedded Context**: System prompt and examples loaded at chain creation time

## Common Development Commands

### 🐳 Docker Development (Recommended)

```bash
# Complete setup with Docker
cp .env.template .env  # Configure your OPENAI_API_KEY first
docker-compose up --build

# Development commands
docker-compose up -d          # Run in background
docker-compose logs -f        # View logs
docker-compose down           # Stop services
docker-compose build --no-cache  # Rebuild from scratch

# Access running container
docker-compose exec lineage-guardian bash
```

### 💻 Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (required)
export OPENAI_API_KEY="your-openai-key"

# Run Streamlit app
cd src
streamlit run app.py
```

### 🌐 Access Points
- **Streamlit App**: http://localhost:8501
- **Health Check**: http://localhost:8501/_stcore/health

## Key Technical Details

### Environment Configuration
- **Required Variables**: `OPENAI_API_KEY` (GPT-4o-mini)
- **Configuration Files**: `.env` (runtime), `.env.template` (template)
- **Docker Integration**: Environment variables passed through docker-compose
- **Streamlit Config**: Automated server configuration for containerization

### State Management
- **State Type**: `LineageState` - TypedDict managing conversation flow and analysis results
- **Flow States**: initial → lineage_analysis → completed
- **Message History**: LangChain messages for conversation continuity and user display

### Processing Pipeline
1. **Entry Point** - Validates both inputs (SHOW CREATE TABLE + source code) and initializes state
2. **Lineage Analysis** - Chain invokes LineageAnalyzerTool with embedded system prompt and examples
3. **Lineage Processor** - Extracts structured output, formats for display, prepares Excel generation
4. **Excel Generation** - Creates .xlsx with two sheets using pandas and openpyxl

### Streamlit Integration Features
- **Dual File Upload**: Separate uploaders for SHOW CREATE TABLE and source code
- **File Type Detection**: Automatic detection of SQL (.sql) vs PySpark (.py)
- **Real-time Progress**: 5-step progress bar with status messages
- **Results Display**: Formatted preview with first 3 entries of each lineage type
- **Excel Download**: Direct .xlsx download with auto-generated filename
- **Error Handling**: User-friendly error messages with troubleshooting hints
- **Corporate Theme**: Blue/orange color scheme with gradients and modern UI

### Docker Infrastructure
- **Multi-stage Build**: Optimized Dockerfile with security best practices
- **Health Checks**: Built-in health monitoring for container orchestration
- **Volume Management**: Optional development volumes for live code editing
- **Network Isolation**: Dedicated Docker network for service communication
- **Non-root User**: Security hardened container with dedicated app user

### Tool Integration Pattern (Simplified)

Following the optimized pattern without redundant nodes:

```python
# 1. Chain Node - Invokes tool directly with embedded prompt and examples
def lineage_analysis_node(state: LineageState) -> Dict[str, Any]:
    result = lineage_analysis_chain.invoke({
        "show_create_table": state["show_create_table"],
        "source_code": state["source_code"],
        "code_type": state["code_type"],
        "table_name": state["table_name"],
    })
    # Returns AIMessage with tool_calls containing structured LineageAnalysisOutput
    current_messages = state.get("messages", [])
    current_messages.append(result)
    state.update({"messages": current_messages})
    return state

# 2. Processor Node - Extracts and processes directly
def lineage_processor_node(state: LineageState) -> Dict[str, Any]:
    tool_call_id, tool_data = get_last_tool_id_and_args(state)
    column_lineage = tool_data.get("TRAZABILIDAD_COLUMNA", [])
    table_lineage = tool_data.get("TRAZABILIDAD_FUENTE", [])

    # Format and store results
    state.update({
        "column_lineage": column_lineage,
        "table_lineage": table_lineage,
        "lineage_json": {
            "TRAZABILIDAD_COLUMNA": column_lineage,
            "TRAZABILIDAD_FUENTE": table_lineage,
        },
        "current_step": "completed",
    })
    return state
```

### Lineage Analysis Methodology

The agent follows these steps (defined in system prompt):

#### 4.1. Schema and Context Recognition
- Detects all data sources from both SQL and PySpark code
- Builds alias → physical table mapping
- Identifies relevant transformations (SELECT, withColumn, joins, filters, etc.)

#### 4.2. Column-Level Analysis
- Parses SHOW CREATE TABLE to get final column list
- For each final column:
  - Extracts complete transformation expression (NEVER summarized)
  - Identifies source tables and columns
  - Classifies transformation type
  - Documents joins, filters, and risks

#### 4.3. Table-Level Analysis
- For each physical table (e.g., catalog_lhcl_prod_bcp.*):
  - Identifies aliases used
  - Determines participation type (FROM, INNER JOIN, LEFT JOIN, etc.)
  - Extracts relevant filters (WHERE, ON conditions)
  - Notes warnings about inherited filters or complex joins

### Excel Output Structure

Generated using `utils/excel_generator.py`:

#### Sheet 1: Trazabilidad de Columnas
- Tabla_Final
- Columna_Final
- Tablas_Fuente (list converted to comma-separated string)
- Campos_Fuente
- Expresion_de_Transformacion (complete, never summarized)
- Tipo_de_Transformacion
- Joins_y_Filtros
- Riesgos
- Notas

#### Sheet 2: Trazabilidad de Fuentes
- Tabla_Fuente
- Alias (list converted to comma-separated string)
- Tipo_de_Participacion
- Filtros
- Advertencias

**Features**:
- Auto-adjusted column widths (max 80 characters)
- List fields automatically converted to comma-separated strings
- Clean formatting with openpyxl

## File Structure

```
llm-scope-traceability-agent/
├── src/
│   ├── app.py                      # Streamlit web application with blue/orange theme
│   ├── models/
│   │   └── lineage.py              # Pydantic models (ColumnLineage, TableLineage)
│   ├── services/
│   │   ├── states.py               # LangGraph state definition (LineageState)
│   │   ├── chains/
│   │   │   └── lineage_chain.py    # Chain with embedded system prompt and examples
│   │   ├── tools/
│   │   │   └── lineage_analyzer.py # LineageAnalyzerTool with structured output
│   │   └── graphs/
│   │       └── lineage_graph.py    # Simplified 3-node LangGraph workflow
│   └── utils/
│       ├── graph_utils.py          # get_last_tool_id_and_args, add_tool_message_to_state
│       └── excel_generator.py      # Excel generation with pandas/openpyxl
├── reference_files/                # Embedded in chain at runtime
│   ├── system_prompt_trazabilidad.txt  # Master system prompt
│   ├── ejemplo_showcreatetable.txt
│   ├── ejemplo_script_sparksql.txt
│   ├── ejemplo_script_pyspark.txt
│   ├── json_trazabilidad_columna.txt
│   └── json_trazabilidad_fuente.txt
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Container definition
├── docker-compose.yml              # Service orchestration
├── .env.template                   # Environment configuration template
├── .env                            # Runtime environment variables (not in git)
├── .dockerignore                   # Docker build exclusions
├── .gitignore                      # Git exclusions
├── README.md                       # User documentation
├── CLAUDE.md                       # This technical documentation
└── GRAPH_FLOW.md                   # Graph architecture documentation
```

## Development Workflow

### 1. Local Development
```bash
# Start with Docker (recommended)
cp .env.template .env  # Add your OPENAI_API_KEY
docker-compose up --build

# Or local development
pip install -r requirements.txt
export OPENAI_API_KEY="your-key"
cd src && streamlit run app.py
```

### 2. Making Changes
- **Adding Features**: Follow the simplified Chain → Processor pattern
- **Modifying Agent**: Update `lineage_chain.py` (prompt) or `lineage_analyzer.py` (tool schema)
- **UI Changes**: Edit `app.py` - maintain blue/orange color scheme
- **Testing**: Use example files from `reference_files/`
- **Debugging**: Check Docker logs with `docker-compose logs -f`

### 3. Graph Modifications
- Graph architecture in `src/services/graphs/lineage_graph.py`
- Follow the optimized pattern: entry → analysis → processor → END
- Use `get_last_tool_id_and_args()` and `add_tool_message_to_state()` utilities
- Reference `GRAPH_FLOW.md` for architectural decisions

## User Workflow

### Complete User Experience
1. **Access**: Open http://localhost:8501
2. **Upload Files**:
   - SHOW CREATE TABLE file (.txt or .sql)
   - Source code file (.txt, .sql, or .py)
3. **Optional**: Enter full table name (catalog.schema.table)
4. **Process**: Click "🚀 Analizar Trazabilidad" button
5. **Monitor**: Real-time progress bar (5 steps) with status messages
6. **Review**: See formatted preview of first 3 column and table entries
7. **Download**: Click "📥 Descargar Trazabilidad (Excel)" to get .xlsx file

### Output File Format
Excel file with timestamp in filename: `lineage_{table_name}_{timestamp}.xlsx`

## Troubleshooting

### Common Issues
1. **Missing API Key**: App shows configuration error if `OPENAI_API_KEY` is missing
2. **Docker Issues**: Check logs with `docker-compose logs -f`
3. **Dependency Conflicts**: Ensure exact versions in requirements.txt
4. **File Upload Errors**: Verify file type (.txt, .sql, .py) and non-empty content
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
docker-compose exec lineage-guardian bash
```

### Environment Setup
- Ensure `.env` file exists with valid `OPENAI_API_KEY`
- Verify Docker and docker-compose are installed
- Check firewall/network settings for port 8501
- Reference files must be in `reference_files/` directory

## Integration Points

- **File Processing**: Streamlit file_uploader with validation for dual inputs
- **Real-time Updates**: Progress bar with 5 distinct steps
- **Result Visualization**: Formatted preview + full Excel download
- **Excel Generation**: pandas + openpyxl with auto-column-width
- **Error Recovery**: Graceful error handling with user guidance
- **Container Health**: Built-in health checks and restart policies
- **Logging**: Loguru for structured logging

## Important Files for Development

- `src/app.py` - Main Streamlit application with blue/orange corporate theme
- `src/services/graphs/lineage_graph.py` - Simplified 3-node workflow
- `src/services/chains/lineage_chain.py` - Chain with embedded system prompt and examples
- `src/services/tools/lineage_analyzer.py` - Tool with Pydantic structured output
- `src/models/lineage.py` - Pydantic models for lineage entries
- `src/utils/excel_generator.py` - Excel file generation logic
- `reference_files/system_prompt_trazabilidad.txt` - Master system prompt (CRITICAL)
- `docker-compose.yml` - Service definition and orchestration
- `Dockerfile` - Container build configuration
- `.env` - Runtime configuration (keep secure, not in version control)
- `GRAPH_FLOW.md` - Architectural documentation

## Design Philosophy

1. **Simplicity**: 3-node graph, single specialized agent
2. **Embeddedness**: System prompt and examples loaded at chain creation
3. **Structure**: Pydantic models guarantee output format
4. **User Experience**: Dual file upload, progress tracking, Excel output
5. **Corporate Identity**: Blue/orange theme reflecting company colors
6. **Production Ready**: Dockerized, health checks, error handling
