"""
Lineage Guardian - Data Lineage Traceability Agent
Streamlit Application with blue/orange corporate theme
"""
import streamlit as st
import os
from datetime import datetime
from loguru import logger

from services.graphs.lineage_graph import lineage_guardian_graph
from models.lineage import LineageRequest
from utils.excel_generator import generate_lineage_excel, format_lineage_for_display


# Configure page
st.set_page_config(
    page_title="Lineage Guardian",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS with blue/orange corporate theme
st.markdown(
    """
<style>
    /* Corporate blue/orange theme - minimalist design */
    :root {
      /* Typography */
      --font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
      --font-weight-normal: 400;
      --font-weight-bold: 600;

      /* Blue palette (primary) */
      --color-primary-blue: #1e3a8a;
      --color-secondary-blue: #3b82f6;
      --color-light-blue: #dbeafe;
      --color-background-blue: #f0f7ff;

      /* Orange palette (accent) */
      --color-primary-orange: #ea580c;
      --color-secondary-orange: #fb923c;
      --color-light-orange: #fed7aa;

      /* Neutral colors */
      --color-background: #f8fafc;
      --color-card-bg: #ffffff;
      --color-text-primary: #1e293b;
      --color-text-secondary: #64748b;
      --color-border: #e2e8f0;

      /* Dimensions */
      --border-radius: 12px;
      --border-radius-small: 8px;
      --spacing-unit: 1rem;
    }

    /* Global styles */
    body, input, select, textarea, button {
      font-family: var(--font-family) !important;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Main container */
    .main {
        background-color: var(--color-background);
    }

    /* Custom header with gradient */
    .main-header {
        text-align: center;
        padding: 2.5rem 1rem;
        background: linear-gradient(135deg, var(--color-primary-blue) 0%, var(--color-secondary-blue) 50%, var(--color-primary-orange) 100%);
        color: white;
        border-radius: var(--border-radius);
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }

    .main-header h1 {
        font-size: 2.5rem;
        font-weight: var(--font-weight-bold);
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
    }

    .main-header p {
        font-size: 1.1rem;
        opacity: 0.95;
        font-weight: var(--font-weight-normal);
    }

    /* Upload section cards */
    .upload-card {
        background-color: var(--color-card-bg);
        border: 2px solid var(--color-border);
        border-radius: var(--border-radius);
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }

    .upload-card:hover {
        border-color: var(--color-secondary-blue);
        box-shadow: 0 4px 8px rgba(59, 130, 246, 0.15);
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--color-primary-blue), var(--color-secondary-blue));
        color: white;
        border: none;
        border-radius: var(--border-radius-small);
        padding: 0.75rem 2rem;
        font-weight: var(--font-weight-bold);
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(30, 58, 138, 0.2);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(30, 58, 138, 0.3);
    }

    /* Download button (orange) */
    .stDownloadButton > button {
        background: linear-gradient(135deg, var(--color-primary-orange), var(--color-secondary-orange));
        color: white;
        border: none;
        border-radius: var(--border-radius-small);
        padding: 0.75rem 2rem;
        font-weight: var(--font-weight-bold);
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(234, 88, 12, 0.2);
    }

    .stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(234, 88, 12, 0.3);
    }

    /* File uploader */
    .stFileUploader {
        border: 2px dashed var(--color-border);
        border-radius: var(--border-radius);
        padding: 1.5rem;
        background-color: var(--color-background-blue);
        transition: all 0.3s ease;
    }

    .stFileUploader:hover {
        border-color: var(--color-secondary-blue);
        background-color: var(--color-light-blue);
    }

    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, var(--color-secondary-blue), var(--color-secondary-orange));
    }

    /* Info boxes */
    .stAlert {
        border-radius: var(--border-radius-small);
        border-left: 4px solid var(--color-secondary-blue);
    }

    /* Success box with orange accent */
    .success-box {
        background: linear-gradient(135deg, #d4edda 0%, var(--color-light-orange) 100%);
        border-left: 4px solid var(--color-primary-orange);
        padding: 1rem;
        border-radius: var(--border-radius-small);
        margin: 1rem 0;
    }

    /* Step indicators */
    .step-indicator {
        display: inline-block;
        background: var(--color-secondary-blue);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: var(--font-weight-bold);
        margin-right: 0.5rem;
    }

    /* Results card */
    .results-card {
        background-color: var(--color-card-bg);
        border: 1px solid var(--color-light-blue);
        border-radius: var(--border-radius);
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.1);
    }

    /* Section headers */
    h2, h3 {
        color: var(--color-primary-blue);
        font-weight: var(--font-weight-bold);
    }

    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem 1rem;
        color: var(--color-text-secondary);
        font-size: 0.875rem;
        margin-top: 3rem;
        border-top: 1px solid var(--color-border);
    }

    /* Orange accent badges */
    .orange-badge {
        background-color: var(--color-light-orange);
        color: var(--color-primary-orange);
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: var(--font-weight-bold);
        font-size: 0.875rem;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Main header
st.markdown(
    """
<div class="main-header">
    <h1>🛡️ Lineage Guardian</h1>
    <p>El guardián de tu trazabilidad column-level y table-level</p>
</div>
""",
    unsafe_allow_html=True,
)


# Check environment variables
def check_environment():
    """Check if required environment variables are set"""
    if not os.getenv("OPENAI_API_KEY"):
        st.error(
            """
        ⚠️ **Configuración Requerida**

        La variable de entorno `OPENAI_API_KEY` es necesaria para el funcionamiento del agente.

        Por favor, configura tu API key de OpenAI.
        """
        )
        return False
    return True


# Initialize session state
if "processing_complete" not in st.session_state:
    st.session_state.processing_complete = False
if "processing_results" not in st.session_state:
    st.session_state.processing_results = None
if "processing_error" not in st.session_state:
    st.session_state.processing_error = None

# Check environment
if not check_environment():
    st.stop()

# File upload section
st.markdown("## 📁 Cargar Archivos de Entrada")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📋 SHOW CREATE TABLE")
    show_create_file = st.file_uploader(
        "Sube el archivo con el SHOW CREATE TABLE de la tabla destino",
        type=["txt", "sql"],
        key="show_create",
        help="Archivo con la definición del esquema de la tabla destino",
    )

with col2:
    st.markdown("### 💻 Script de Código")
    source_code_file = st.file_uploader(
        "Sube el script que genera la tabla (SQL o PySpark)",
        type=["txt", "sql", "py"],
        key="source_code",
        help="Archivo con el código fuente SQL o PySpark que genera la tabla",
    )

# Display file info
if show_create_file or source_code_file:
    st.markdown("---")
    info_col1, info_col2 = st.columns(2)

    with info_col1:
        if show_create_file:
            st.info(
                f"""
            ✅ **SHOW CREATE TABLE cargado**
            - Nombre: {show_create_file.name}
            - Tamaño: {len(show_create_file.read())} bytes
            """
            )
            show_create_file.seek(0)

    with info_col2:
        if source_code_file:
            st.info(
                f"""
            ✅ **Script cargado**
            - Nombre: {source_code_file.name}
            - Tamaño: {len(source_code_file.read())} bytes
            """
            )
            source_code_file.seek(0)

# Optional table name input
st.markdown("---")
table_name = st.text_input(
    "📊 Nombre de la tabla (opcional)",
    placeholder="catalog_lhcl_prod_bcp.schema.table_name",
    help="Nombre completo de la tabla en formato catalog.schema.table",
)

# Processing section
if show_create_file is not None and source_code_file is not None:

    # Reset states when new files are uploaded
    if st.session_state.get("last_files") != (
        show_create_file.name,
        source_code_file.name,
    ):
        st.session_state.processing_complete = False
        st.session_state.processing_results = None
        st.session_state.processing_error = None
        st.session_state.last_files = (show_create_file.name, source_code_file.name)

    # Process button
    st.markdown("---")
    if st.button("🚀 Analizar Trazabilidad", type="primary", use_container_width=True):

        try:
            # Read file contents
            show_create_content = show_create_file.read().decode("utf-8")
            source_code_content = source_code_file.read().decode("utf-8")

            # Determine code type
            code_extension = os.path.splitext(source_code_file.name)[1].lower()
            code_type = "pyspark" if code_extension == ".py" else "sql"

            if not show_create_content.strip() or not source_code_content.strip():
                st.error("❌ Los archivos no pueden estar vacíos")
                st.stop()

            # Create request
            request = LineageRequest(
                show_create_table=show_create_content,
                source_code=source_code_content,
                code_type=code_type,
                table_name=table_name if table_name.strip() else None,
            )

            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()

            # Initialize state
            initial_state = {
                "show_create_table": request.show_create_table,
                "source_code": request.source_code,
                "code_type": request.code_type,
                "table_name": request.table_name,
                "messages": [],
                "current_step": "initial",
                "dialog_state": "initial",
                "waiting_for_response": False,
                "schema_analysis": None,
                "code_analysis": None,
                "column_lineage": None,
                "table_lineage": None,
                "lineage_json": None,
                "error_message": None,
                "processing_metadata": {},
                "final_result": None,
            }

            logger.info(f"Processing lineage analysis for {table_name or 'unknown table'}")

            # Update progress
            status_text.markdown("🔄 **Paso 1/5:** Inicializando análisis...")
            progress_bar.progress(10)

            # Run the graph
            status_text.markdown("🔄 **Paso 2/5:** Analizando esquema de la tabla...")
            progress_bar.progress(30)

            status_text.markdown("🔄 **Paso 3/5:** Analizando código fuente...")
            progress_bar.progress(50)

            status_text.markdown("🔄 **Paso 4/5:** Generando trazabilidad...")
            progress_bar.progress(70)

            result = lineage_guardian_graph.invoke(initial_state)

            status_text.markdown("🔄 **Paso 5/5:** Preparando resultados...")
            progress_bar.progress(90)

            # Check for errors
            if result.get("current_step") == "error":
                st.session_state.processing_error = result.get(
                    "error_message", "Unknown error"
                )
                raise Exception(st.session_state.processing_error)

            # Store results
            st.session_state.processing_results = result
            st.session_state.processing_complete = True

            progress_bar.progress(100)
            status_text.markdown("✅ **Análisis completado exitosamente!**")

        except Exception as e:
            logger.error(f"Error processing lineage analysis: {e}")
            st.session_state.processing_error = str(e)
            st.error(f"❌ Error en el procesamiento: {str(e)}")

# Display results
if st.session_state.processing_complete and st.session_state.processing_results:

    result = st.session_state.processing_results
    st.markdown("---")

    # Display message history
    messages = result.get("messages", [])
    for msg in messages:
        if hasattr(msg, "content") and msg.content.strip():
            if hasattr(msg, "__class__") and "AI" in msg.__class__.__name__:
                st.markdown(msg.content)

    # Results section
    st.markdown("---")
    lineage_json = result.get("lineage_json")

    if lineage_json:
        # Display formatted preview
        st.markdown(format_lineage_for_display(lineage_json))

        # Generate Excel file
        excel_data = generate_lineage_excel(lineage_json)

        # Download button
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        table_name_clean = (result.get("table_name") or "lineage").replace(".", "_")
        download_filename = f"lineage_{table_name_clean}_{timestamp}.xlsx"

        st.markdown("---")
        st.markdown("## 📥 Descargar Resultados")

        st.download_button(
            label="📥 Descargar Trazabilidad (Excel)",
            data=excel_data,
            file_name=download_filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

        st.markdown(
            """
        <div class="success-box">
            <strong>🎉 Análisis completado exitosamente!</strong><br>
            Tu archivo Excel contiene dos pestañas:<br>
            • <strong>Trazabilidad de Columnas:</strong> Mapeo detallado column-level<br>
            • <strong>Trazabilidad de Fuentes:</strong> Mapeo table-level con filtros y condiciones
        </div>
        """,
            unsafe_allow_html=True,
        )

    else:
        st.error("❌ No se pudo generar la trazabilidad")

# Error handling
elif st.session_state.processing_error:
    st.markdown("---")
    st.error(
        f"""
    ❌ **Error en el Procesamiento**

    {st.session_state.processing_error}

    Por favor, verifica tus archivos e intenta nuevamente.
    """
    )

# Footer
st.markdown("---")
st.markdown(
    """
<div class="footer">
    <p><strong>Lineage Guardian</strong> • Powered by LangGraph & GPT-4o-mini</p>
    <p>🛡️ El guardián de tu trazabilidad column-level y table-level</p>
</div>
""",
    unsafe_allow_html=True,
)
