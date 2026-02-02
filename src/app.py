import streamlit as st
import os
from datetime import datetime
from loguru import logger
from typing import Optional
import threading
import time

from services.graphs.translation_graph import sql_to_pyspark_graph
from models.translation import TranslationRequest


# Configure page
st.set_page_config(
    page_title="experiMentor • SQL → PySpark",
    page_icon="⚡",
    layout="centered", #wide
    initial_sidebar_state="collapsed",
)
base_css="""
/* ====== Tema azul + Open Sans ====== */
:root {
  /* Tipografía */
  --font-family: 'Open Sans', Arial, sans-serif;
  --font-weight-normal: 400;
  --font-weight-bold: 600;

  /* Tamaños (tus valores originales) */
  --font-size-body: 12px;
  --font-size-label: 14px;
  --font-size-test-notice: 12px;
  --font-size-input: 14px;
  --font-size-header: 20px;
  --font-size-paragraph: 14px;
  --font-size-link: 12px;
  --font-size-error: 12px;
  --font-size-html-h1: 28px;
  --font-size-html-h2: 20px;
  --font-size-html-h3: 16px;
  --font-size-html-h4: 14px;
  --font-size-html-h5: 12px;
  --font-size-html-h6: 10px;
  --font-size-subheader: 14px;

  /* Paleta AZUL */
  --color-background: #f5f8ff;
  --color-test-notice-text: #1e40af;
  --color-test-notice-bg: #eef2ff;
  --color-test-notice-border: #c7d2fe;

  --color-card-bg: #ffffff;
  --color-card-border: #dbeafe;
  --color-card-shadow: rgba(37, 99, 235, 0.06);

  --color-link: #2563eb;
  --color-header: #1e3a8a;
  --color-label: #334155;
  --color-input-border: #c7d2fe;
  --color-input-text: #334155;
  --color-focus-border: #2563eb;
  --color-submit-btn-bg: #1d4ed8;
  --color-submit-btn-text: #ffffff;
  --color-error: #dc2626;
  --color-required: #1d4ed8;
  --color-clear-button-bg: #94a3b8;
  --color-html-text: #475569;
  --color-html-link: #2563eb;
  --color-header-subtext: #64748b;

  /* Bordes / spacing / dimensiones (tus valores) */
  --border-radius-card: 8px;
  --border-radius-input: 6px;
  --border-radius-clear-btn: 50%;
  --card-border-radius: 8px;

  --padding-container-top: 24px;
  --padding-card: 24px;
  --padding-test-notice-vertical: 12px;
  --padding-test-notice-horizontal: 24px;
  --margin-bottom-card: 16px;
  --padding-form-input: 12px;
  --card-padding: 24px;
  --card-margin-bottom: 16px;

  --container-width: 448px;
  --submit-btn-height: 48px;
  --checkbox-size: 18px;

  --box-shadow-card: 0px 4px 16px 0px var(--color-card-shadow);
  --opacity-placeholder: 0.5;
}

/* Forzar uso de Open Sans en todo */
body, input, select, textarea, button {
  font-family: var(--font-family) !important;
}

/* Estados de foco y botón enviar en azul */
input:focus, select:focus, textarea:focus {
  outline: 2px solid var(--color-focus-border) !important;
  border-color: var(--color-focus-border) !important;
}
button[type="submit"] {
  background: var(--color-submit-btn-bg) !important;
  color: var(--color-submit-btn-text) !important;
  border: 1px solid var(--color-submit-btn-bg) !important;
  height: var(--submit-btn-height);
  border-radius: var(--border-radius-input);
}
button[type="submit"]:hover { filter: brightness(0.96); }
button[type="submit"]:active { filter: brightness(0.92); }

/* Logo centrado arriba del formulario (cambia la URL) */
/* Replace the existing body::before with this for the top logo */
body::before {
  content: "";
  display: block;
  height: 48px;
  width: 150px; /* Width of just the first logo */
  margin: 8px auto 16px; /* Center horizontally with auto margins */
  background-image: url('https://upload.wikimedia.org/wikipedia/commons/0/0d/Logo-bcp-vector.svg');
  background-repeat: no-repeat;
  background-position: center; /* Center the logo */
  background-size: contain; /* Size appropriately */
  opacity: 0.98;
}

/* Add this for the bottom logo */
body::after {
  content: "";
  display: block;
  height: 48px;
  width: 70px; /* Width of just the second logo */
  margin: 16px auto 8px; /* Center horizontally with auto margins */
  background-image: url('https://lh3.googleusercontent.com/d/1FuktbEWdVSB1OTAVjeKiq8che2p7bT_g');
  background-repeat: no-repeat;
  background-position: center; /* Center the logo */
  background-size: 80px auto; /* Size appropriately */
  opacity: 0.98;
  position: fixed; /* Fix at the bottom */
  bottom: 20px; /* Distance from bottom */
  left: 50%; /* Center horizontally */
  transform: translateX(-50%); /* Adjust for perfect centering */
}
"""
# Custom CSS with new styling from n8n workflow
# Duplicamos selectores para compatibilidad
extra_css = """
/* Scope robusto para Streamlit */
.stApp { background-color: var(--color-background); }

/* Top logo (BCP) */
.stApp::before, body::before {
  content: "";
  display: block;
  height: 48px;
  width: 150px;
  margin: 8px auto 16px;
  background-image: url('https://upload.wikimedia.org/wikipedia/commons/0/0d/Logo-bcp-vector.svg');
  background-repeat: no-repeat;
  background-position: center;
  background-size: contain;
  opacity: 0.98;
}

/* Bottom logo (búho) */
.stApp::after, body::after {
  content: "";
  display: block;
  height: 48px;
  width: 70px;
  margin: 16px auto 8px;
  background-image: url('https://lh3.googleusercontent.com/d/1FuktbEWdVSB1OTAVjeKiq8che2p7bT_g');
  background-repeat: no-repeat;
  background-position: center;
  background-size: 80px auto;
  opacity: 0.98;
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  pointer-events: none;
}

/* Contenedor tipo "card" como n8n */
.form-card {
  max-width: var(--container-width, 448px);
  margin: 12px auto 24px;
  padding: var(--card-padding, 24px);
  background: var(--color-card-bg, #fff);
  border: 1px solid var(--color-card-border, #dbeafe);
  border-radius: var(--card-border-radius, 8px);
  box-shadow: var(--box-shadow-card, 0px 4px 16px rgba(37,99,235,0.06));
}

/* Títulos y labels */
.form-card h1 {
  margin: 0 0 8px 0;
  font-size: 22px;
  color: var(--color-header, #1e3a8a);
  text-align: center;
  font-weight: 600;
}
.form-subtitle {
  text-align: center;
  color: var(--color-header-subtext, #64748b);
  margin-bottom: 16px;
}

/* Botón primario */
.stButton > button {
  background: var(--color-submit-btn-bg, #1d4ed8) !important;
  color: var(--color-submit-btn-text, #fff) !important;
  border: 1px solid var(--color-submit-btn-bg, #1d4ed8) !important;
  height: var(--submit-btn-height, 48px);
  border-radius: var(--border-radius-input, 6px);
}
.stButton > button:hover { filter: brightness(0.96); }
.stButton > button:active { filter: brightness(0.92); }

/* Inputs */
.stTextInput > div > div > input,
.stFileUploader > div > div {
  border: 1px solid var(--color-input-border, #c7d2fe);
  border-radius: var(--border-radius-input, 6px);
}
"""

st.markdown(
    """
<style>
    /* ====== Tema azul + Open Sans ====== */
    :root {
      /* Tipografía */
      --font-family: 'Open Sans', Arial, sans-serif;
      --font-weight-normal: 400;
      --font-weight-bold: 600;

      /* Tamaños (tus valores originales) */
      --font-size-body: 12px;
      --font-size-label: 14px;
      --font-size-test-notice: 12px;
      --font-size-input: 14px;
      --font-size-header: 20px;
      --font-size-paragraph: 14px;
      --font-size-link: 12px;
      --font-size-error: 12px;
      --font-size-html-h1: 28px;
      --font-size-html-h2: 20px;
      --font-size-html-h3: 16px;
      --font-size-html-h4: 14px;
      --font-size-html-h5: 12px;
      --font-size-html-h6: 10px;
      --font-size-subheader: 14px;

      /* Paleta AZUL */
      --color-background: #f5f8ff;
      --color-test-notice-text: #1e40af;
      --color-test-notice-bg: #eef2ff;
      --color-test-notice-border: #c7d2fe;

      --color-card-bg: #ffffff;
      --color-card-border: #dbeafe;
      --color-card-shadow: rgba(37, 99, 235, 0.06);

      --color-link: #2563eb;
      --color-header: #1e3a8a;
      --color-label: #334155;
      --color-input-border: #c7d2fe;
      --color-input-text: #334155;
      --color-focus-border: #2563eb;
      --color-submit-btn-bg: #1d4ed8;
      --color-submit-btn-text: #ffffff;
      --color-error: #dc2626;
      --color-required: #1d4ed8;
      --color-clear-button-bg: #94a3b8;
      --color-html-text: #475569;
      --color-html-link: #2563eb;
      --color-header-subtext: #64748b;

      /* Bordes / spacing / dimensiones */
      --border-radius-card: 8px;
      --border-radius-input: 6px;
      --border-radius-clear-btn: 50%;
      --card-border-radius: 8px;

      --padding-container-top: 24px;
      --padding-card: 24px;
      --padding-test-notice-vertical: 12px;
      --padding-test-notice-horizontal: 24px;
      --margin-bottom-card: 16px;
      --padding-form-input: 12px;
      --card-padding: 24px;
      --card-margin-bottom: 16px;

      --container-width: 448px;
      --submit-btn-height: 48px;
      --checkbox-size: 18px;

      --box-shadow-card: 0px 4px 16px 0px var(--color-card-shadow);
      --opacity-placeholder: 0.5;
    }

    /* Forzar uso de Open Sans en todo */
    body, input, select, textarea, button {
      font-family: var(--font-family) !important;
    }

    /* Estados de foco y botón enviar en azul */
    input:focus, select:focus, textarea:focus {
      outline: 2px solid var(--color-focus-border) !important;
      border-color: var(--color-focus-border) !important;
    }
    button[type="submit"] {
      background: var(--color-submit-btn-bg) !important;
      color: var(--color-submit-btn-text) !important;
      border: 1px solid var(--color-submit-btn-bg) !important;
      height: var(--submit-btn-height);
      border-radius: var(--border-radius-input);
    }
    button[type="submit"]:hover { filter: brightness(0.96); }
    button[type="submit"]:active { filter: brightness(0.92); }
    /* 1) Reservar espacio para el logo superior */
    :root{
        /* Ajusta aquí y el padding se recalcula solo */
        --logo-w: 220px;   /* ancho del logo */
        --logo-h: 72px;    /* alto del logo */
        --logo-top: 40px;  /* separación desde el borde superior */
        --pad-extra: 28px; /* colchón adicional para que no se corte */
    }

        /* Reserva espacio arriba en función del tamaño real del logo */
    .stApp{ padding-top: calc(var(--logo-h) + var(--logo-top) + var(--pad-extra)); }

        /* Logo superior (BCP) centrado, sin recorte */
    .stApp::before{
        content:"";
        position: fixed;
        top: var(--logo-top);
        left: 50%;
        transform: translateX(-50%);
        width: var(--logo-w);
        height: var(--logo-h);
        background: url('https://upload.wikimedia.org/wikipedia/commons/0/0d/Logo-bcp-vector.svg')
                    no-repeat center / contain;
        z-index: 9999;
    }

    /* Logo inferior */
    .stApp::after {
        content: "";
        position: fixed;
        bottom: 20px;
        left: 50%;
        transform: translateX(-50%);
        width: 80px;
        height: 60px;
        background: url('https://lh3.googleusercontent.com/d/1FuktbEWdVSB1OTAVjeKiq8che2p7bT_g')
                    no-repeat center / contain;
        opacity: 0.98;
        pointer-events: none;
        z-index: 9999;
    }
    
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, var(--color-header), var(--color-submit-btn-bg));
        color: white;
        border-radius: var(--border-radius-card);
        margin-bottom: 2rem;
        font-family: var(--font-family);
    }
    .main-header h1 { color: #fff !important; }
    .form-subtitle   { color: #e2e8f0 !important; }
    .main-header     { text-shadow: 0 1px 2px rgba(0,0,0,.25); }
    .step-container {
        border: 1px solid var(--color-card-border);
        border-radius: var(--border-radius-card);
        padding: var(--padding-card);
        margin: 1rem 0;
        background-color: var(--color-card-bg);
        box-shadow: var(--box-shadow-card);
    }
    .success-box {
        border: 1px solid #d4edda;
        border-radius: var(--border-radius-card);
        padding: 1rem;
        background-color: #d4edda;
        color: #155724;
        margin: 1rem 0;
    }
    .error-box {
        border: 1px solid #f8d7da;
        border-radius: var(--border-radius-card);
        padding: 1rem;
        background-color: #f8d7da;
        color: #721c24;
        margin: 1rem 0;
    }
</style>
""",
    unsafe_allow_html=True,
)

#st.markdown(f"<style>{base_css}\n{extra_css}</style>", unsafe_allow_html=True)

# Main header
st.markdown(
    """
<div class="main-header">
    <h1>experiMentor</h1>
     <div class="form-subtitle">Optimizamos tu campaña y la preparamos para su productivización</div>
</div>
""",
    unsafe_allow_html=True,
)


# Check environment variables
def check_environment():
    """Check if required environment variables are set"""
    missing_vars = []

    if not os.getenv("OPENAI_API_KEY"):
        missing_vars.append("OPENAI_API_KEY")

    if missing_vars:
        st.error(
            f"""
        ⚠️ **Configuración Requerida**
        
        Las siguientes variables de entorno son necesarias:
        - `OPENAI_API_KEY`: Para todos los agentes de IA (evaluación de complejidad, optimización SQL y traducción PySpark)
        
        Variables faltantes: {', '.join(missing_vars)}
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

# Configuration Section
st.markdown("## ⚙️ Configuración")

col_config1, col_config2 = st.columns(2)

with col_config1:
    use_expops_flow = st.toggle(
        "🎯 Flujo ExpOps",
        value=True,
        help="Usa ejemplo de campaña con tabla de rejectados y lógica ExpOps"
    )

with col_config2:
    generate_scope_doc = st.toggle(
        "📊 Generar Documento de Alcance",
        value=False,
        help="Genera documento de trazabilidad (Excel) con lineage columna y tabla"
    )

# File upload section
st.markdown("## 📁 Subir Archivos")

# Primary file upload (SQL/PySpark for translation)
st.markdown("### Código a traducir")
col1, col2 = st.columns([2, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Selecciona tu archivo SQL o PySpark",
        type=["sql", "py"],
        help="Soporta archivos .sql para traducción y .py para refactorización",
        key="main_file"
    )

with col2:
    if uploaded_file:
        st.info(
            f"""
        **Archivo:** {uploaded_file.name}
        **Tamaño:** {len(uploaded_file.read())} bytes
        **Tipo:** {uploaded_file.type}
        """
        )
        uploaded_file.seek(0)  # Reset file pointer

# Conditional inputs for scope document generation
show_create_table_content = None
table_name = None
archetype_code_input_content = None

if generate_scope_doc:
    st.markdown("### Inputs para Documento de Alcance")

    col_scope1, col_scope2 = st.columns(2)

    with col_scope1:
        show_create_table_file = st.file_uploader(
            "📋 SHOW CREATE TABLE (requerido)",
            type=["txt", "sql"],
            help="DDL de la tabla destino para análisis de trazabilidad",
            key="show_create_table"
        )
        if show_create_table_file:
            show_create_table_content = show_create_table_file.read().decode("utf-8")

    with col_scope2:
        archetype_code_input_file = st.file_uploader(
            "📄 Código Archetype (opcional)",
            type=["py"],
            help="Si ya tienes un archetype generado, puedes usarlo directamente para generar solo el documento de alcance",
            key="archetype_input"
        )
        if archetype_code_input_file:
            archetype_code_input_content = archetype_code_input_file.read().decode("utf-8")

    table_name = st.text_input(
        "🏷️ Nombre de tabla destino (opcional)",
        placeholder="catalog.schema.table_name",
        help="Nombre completo de la tabla destino (catalog.schema.table)"
    )

# Email input (optional)
email = st.text_input(
    "📧 Email (opcional)",
    placeholder="tu.email@ejemplo.com",
    help="Para recibir notificaciones del procesamiento",
)

# Processing section
# Determine what processing is possible
can_process_translation = uploaded_file is not None
can_process_scope_only = (
    generate_scope_doc
    and show_create_table_content is not None
    and archetype_code_input_content is not None
    and uploaded_file is None
)
can_process = can_process_translation or can_process_scope_only

if can_process:

    # Reset states when configuration changes
    current_config = f"{uploaded_file.name if uploaded_file else 'none'}_{use_expops_flow}_{generate_scope_doc}"
    if st.session_state.get("last_config") != current_config:
        st.session_state.processing_complete = False
        st.session_state.processing_results = None
        st.session_state.processing_error = None
        st.session_state.last_config = current_config

    # Process button
    button_label = "🚀 Procesar Archivo" if can_process_translation else "📊 Generar Documento de Alcance"
    if st.button(button_label, type="primary", use_container_width=True):

        try:
            # Validate inputs based on processing mode
            if can_process_translation:
                # Read file content
                file_content = uploaded_file.read().decode("utf-8")
                file_extension = os.path.splitext(uploaded_file.name)[1].lower()
                file_type = "sql" if file_extension == ".sql" else "py"

                if not file_content.strip():
                    st.error("❌ El archivo está vacío")
                    st.stop()
            elif can_process_scope_only:
                # Only generating scope document from archetype
                file_content = archetype_code_input_content
                file_type = "py"
            else:
                st.error("❌ Configuración inválida")
                st.stop()

            # Validate scope document inputs if enabled
            if generate_scope_doc and not show_create_table_content:
                st.error("❌ Se requiere el archivo SHOW CREATE TABLE para generar el documento de alcance")
                st.stop()

            # Create request
            request = TranslationRequest(
                file_content=file_content,
                file_type=file_type,
                email=email if email.strip() else None,
                use_expops_flow=use_expops_flow,
                generate_scope_doc=generate_scope_doc,
                show_create_table=show_create_table_content,
                table_name=table_name if table_name and table_name.strip() else None,
                archetype_code_input=archetype_code_input_content if can_process_scope_only else None,
            )

            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()

            # Initialize state
            initial_state = {
                "messages": [],
                "file_content": request.file_content,
                "file_type": request.file_type,
                "user_email": request.email,
                "current_step": "initial",
                "dialog_state": "initial",
                "waiting_for_response": False,
                "complexity_evaluation": None,
                "optimized_sql": None,
                "pyspark_code": None,
                "archetype_code": None,
                "error_message": None,
                "processing_metadata": {
                    "use_expops_flow": request.use_expops_flow,
                    "generate_scope_doc": request.generate_scope_doc,
                    "show_create_table": request.show_create_table,
                    "table_name": request.table_name,
                    "archetype_code_input": request.archetype_code_input,
                },
                "final_result": None,
            }

            logger.info(f"Processing {file_type} file: {uploaded_file.name if uploaded_file else 'archetype input'}")

            # Determine expected steps based on configuration
            expected_steps = []

            if request.file_type == "sql":
                expected_steps = [
                    ("entry_point", "🚀 Inicializando proceso"),
                    ("complexity_evaluation", "🔍 Evaluando complejidad del código"),
                    ("sql_optimization", "⚡ Optimizando consulta SQL para Databricks"),
                    ("pyspark_translation", "🐍 Convirtiendo SQL a PySpark DataFrame API"),
                    ("archetype_alignment", f"🏗️ Alineando al arquetipo corporativo{' ExpOps' if request.use_expops_flow else ''}"),
                ]
            else:  # .py file
                expected_steps = [
                    ("entry_point", "🚀 Inicializando proceso"),
                    ("complexity_evaluation", "🔍 Analizando código PySpark"),
                    ("pyspark_translation", "🔄 Refactorizando código PySpark"),
                    ("archetype_alignment", f"🏗️ Alineando al arquetipo corporativo{' ExpOps' if request.use_expops_flow else ''}"),
                ]

            if request.generate_scope_doc:
                expected_steps.append(("lineage_generation", "📊 Generando documento de trazabilidad"))

            total_steps = len(expected_steps)

            # Container for results from thread
            result_container = {"result": None, "error": None, "completed": False}

            # Function to run graph in thread
            def run_graph():
                try:
                    result_container["result"] = sql_to_pyspark_graph.invoke(initial_state)
                    result_container["completed"] = True
                except Exception as e:
                    result_container["error"] = str(e)
                    result_container["completed"] = True

            # Start graph execution in background thread
            graph_thread = threading.Thread(target=run_graph, daemon=True)
            graph_thread.start()

            # Monitor progress with simulated steps
            step_durations = {
                "entry_point": 1.0,
                "complexity_evaluation": 3.0,
                "sql_optimization": 4.0,
                "pyspark_translation": 5.0,
                "archetype_alignment": 6.0,
                "lineage_generation": 4.0,
            }

            current_step = 0
            for step_key, step_name in expected_steps:
                # Update UI
                progress_percent = int((current_step / total_steps) * 95)  # Max 95% until complete
                status_text.markdown(f"**Paso {current_step + 1}/{total_steps}:** {step_name}")
                progress_bar.progress(progress_percent)

                # Wait for this step's estimated duration or until graph completes
                duration = step_durations.get(step_key, 2.0)
                start_time = time.time()

                while time.time() - start_time < duration:
                    if result_container["completed"]:
                        break
                    time.sleep(0.1)

                current_step += 1

                # If graph completed early, break out
                if result_container["completed"]:
                    break

            # Wait for thread to complete
            graph_thread.join()  # No timeout - wait until completion

            # Check for errors
            if result_container["error"]:
                raise Exception(result_container["error"])

            if not result_container["completed"]:
                raise Exception("Processing failed to complete")

            result = result_container["result"]

            # Final update
            progress_bar.progress(100)
            status_text.markdown("✅ **Procesamiento completado exitosamente**")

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
            status_text.text("✅ Procesamiento completado!")

        except Exception as e:
            logger.error(f"Error processing file: {e}")
            st.session_state.processing_error = str(e)
            st.error(f"❌ Error en el procesamiento: {str(e)}")

# Display results
if st.session_state.processing_complete and st.session_state.processing_results:

    result = st.session_state.processing_results
    st.markdown("---")
    st.markdown("## 📊 Resultados del Procesamiento")

    # Display message history with formatted output
    messages = result.get("messages", [])
    for msg in messages:
        if hasattr(msg, "content") and msg.content.strip():
            # Only show AI messages with formatted content
            if hasattr(msg, "__class__") and "AI" in msg.__class__.__name__:
                st.markdown(msg.content)

    # Results summary
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📈 Resumen de Complejidad")
        complexity = result.get("complexity_evaluation", {})
        if complexity:
            level = complexity.get("complexity_level", "UNKNOWN")
            level_emoji = {"SIMPLE": "🟢", "INTERMEDIO": "🟡", "COMPLEJO": "🔴"}.get(
                level, "⚪"
            )

            st.markdown(
                f"""
            **Nivel:** {level_emoji} {level}
            - **Fuentes:** {complexity.get("sources", 0)}
            - **Subconsultas:** {complexity.get("subqueries", 0)}
            - **JOINs:** {complexity.get("joins", 0)}
            - **Agregaciones:** {complexity.get("aggregations", 0)}
            """
            )

    with col2:
        st.markdown("### 🔧 Procesamiento")
        metadata = result.get("processing_metadata", {})
        st.markdown(
            f"""
        **Archivo:** {uploaded_file.name if uploaded_file else 'Archetype Input'}
        **Tipo:** {result.get("file_type", "").upper()}
        **Pasos completados:** ✅ Complejidad {'✅ Optimización' if result.get('optimized_sql') else ''} ✅ PySpark ✅ Arquetipo
        """
        )

    
    # # Token usage reporting (after summary, before downloads)
    # try:
    #     from pathlib import Path
    #     from utils import token_usage
    #     base_dir = Path(__file__).resolve().parent
    #     prompt_path = base_dir / "services" / "chains" / "archetype_alignment_chain.py"
    #     example_path = base_dir / "services" / "inputs" / "archetype_example.txt"
    #     rules_path = base_dir / "services" / "inputs" / "pyspark_reglas.txt"
    #     utils_path = base_dir / "services" / "inputs" / "archetype_utils.txt"
    #     input_code = result.get("pyspark_code", "")
    #     token_counts = token_usage.get_token_usage_for_alignment_flow(
    #         prompt_path, example_path, rules_path, utils_path, input_code
    #     )
    #     st.markdown("### 🧮 Uso de Tokens en el Prompt de Arquetipo")
    #     st.table([
    #         {"Componente": k, "Tokens": v} for k, v in token_counts.items()
    #     ])
    # except Exception as e:
    #     st.info(f"No se pudo calcular el uso de tokens: {e}")


    # Download buttons for final code
    st.markdown("### 📥 Descargas Disponibles")

    pyspark_code = result.get("pyspark_code", "")
    archetype_code = result.get("archetype_code", "")
    lineage_excel_data = result.get("lineage_excel_data", None)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename_base = os.path.splitext(uploaded_file.name)[0] if uploaded_file else "output"

    # Prepare common metadata for headers
    complexity = result.get("complexity_evaluation", {})
    translation_notes = result.get("processing_metadata", {}).get("translation_notes", "")
    alignment_notes = result.get("processing_metadata", {}).get("alignment_notes", "")
    table_name_result = result.get("processing_metadata", {}).get("table_name", "table")

    # Layout columns based on what's available
    num_outputs = sum([bool(pyspark_code), bool(archetype_code), bool(lineage_excel_data)])

    if num_outputs == 3:
        col1, col2, col3 = st.columns(3)
        cols = [col1, col2, col3]
    elif num_outputs == 2:
        col1, col2 = st.columns(2)
        cols = [col1, col2]
    else:
        cols = [st.container()]

    col_idx = 0

    if pyspark_code:
        with cols[col_idx]:
            # PySpark download
            pyspark_header = f'''"""
Complexity Evaluation:
{complexity}

Translation Notes:
{translation_notes}
"""

'''
            pyspark_final_code = pyspark_header + pyspark_code
            st.download_button(
                label="⬇️ Download PySpark",
                data=pyspark_final_code,
                file_name=f"{filename_base}_pyspark_{timestamp}.py",
                mime="text/x-python",
                use_container_width=True,
            )
        col_idx += 1

    if archetype_code:
        with cols[col_idx]:
            # Archetype download
            archetype_header = f'''"""
Alignment Notes:
{alignment_notes}

Use ExpOps Flow: {result.get("processing_metadata", {}).get("use_expops_flow", False)}
"""

'''
            archetype_final_code = archetype_header + archetype_code
            st.download_button(
                label="⬇️ Download Archetype",
                data=archetype_final_code,
                file_name=f"{filename_base}_archetype_{timestamp}.py",
                mime="text/x-python",
                use_container_width=True,
            )
        col_idx += 1

    if lineage_excel_data:
        with cols[col_idx]:
            # Excel lineage document download
            st.download_button(
                label="📊 Download Documento de Alcance",
                data=lineage_excel_data,
                file_name=f"lineage_{table_name_result}_{timestamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    if pyspark_code or archetype_code or lineage_excel_data:
        st.success(f"🎉 **Procesamiento completado exitosamente!**")
    else:
        st.error("❌ No se pudo generar ningún output")

# Error handling
elif st.session_state.processing_error:
    st.markdown("---")
    st.error(
        f"""
    ❌ **Error en el Procesamiento**
    
    {st.session_state.processing_error}
    
    Por favor, verifica tu archivo e intenta nuevamente.
    """
    )

# Footer
st.markdown("---")
st.markdown(
    """
<div style='text-align: center; color: #666; padding: 1rem;'>
    <small>SQL to PySpark Translator • Powered by LangGraph & Streamlit</small>
</div>
""",
    unsafe_allow_html=True,
)
