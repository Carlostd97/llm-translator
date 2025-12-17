import streamlit as st
import os
from datetime import datetime
from loguru import logger
from typing import Optional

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

# File upload section
st.markdown("## 📁 Subir Archivo")

col1, col2 = st.columns([2, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Selecciona tu archivo SQL o PySpark",
        type=["sql", "py"],
        help="Soporta archivos .sql para traducción y .py para refactorización",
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

# Email input (optional)
email = st.text_input(
    "📧 Email (opcional)",
    placeholder="tu.email@ejemplo.com",
    help="Para recibir notificaciones del procesamiento",
)

# Processing section
if uploaded_file is not None:

    # Reset states when new file is uploaded
    if st.session_state.get("last_file_name") != uploaded_file.name:
        st.session_state.processing_complete = False
        st.session_state.processing_results = None
        st.session_state.processing_error = None
        st.session_state.last_file_name = uploaded_file.name

    # Process button
    if st.button("🚀 Procesar Archivo", type="primary", use_container_width=True):

        try:
            # Read file content
            file_content = uploaded_file.read().decode("utf-8")
            file_extension = os.path.splitext(uploaded_file.name)[1].lower()
            file_type = "sql" if file_extension == ".sql" else "py"

            if not file_content.strip():
                st.error("❌ El archivo está vacío")
                st.stop()

            # Create request
            request = TranslationRequest(
                file_content=file_content,
                file_type=file_type,
                email=email if email.strip() else None,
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
                "error_message": None,
                "processing_metadata": {},
                "final_result": None,
            }

            logger.info(f"Processing {file_type} file: {uploaded_file.name}")

            # Update progress
            status_text.text("🔄 Inicializando procesamiento...")
            progress_bar.progress(10)

            # Run the graph
            status_text.text("🧠 Ejecutando agentes IA...")
            progress_bar.progress(30)

            result = sql_to_pyspark_graph.invoke(initial_state)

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
        **Archivo:** {uploaded_file.name}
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
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename_base = os.path.splitext(uploaded_file.name)[0]
    
    # Prepare common metadata for headers
    complexity = result.get("complexity_evaluation", {})
    translation_notes = result.get("processing_metadata", {}).get("translation_notes", "")
    alignment_notes = result.get("processing_metadata", {}).get("alignment_notes", "")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if pyspark_code:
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
                label="⬇️ Download final PySpark",
                data=pyspark_final_code,
                file_name=f"pyspark_{timestamp}.py",
                mime="text/x-python",
                use_container_width=True,
            )
        else:
            st.info("PySpark code not available")
    
    with col2:
        if archetype_code:
            # Archetype download
            archetype_header = f'''"""
Alignment Notes:
{alignment_notes}
"""

'''
            archetype_final_code = archetype_header + archetype_code
            st.download_button(
                label="⬇️ Download final Archetype",
                data=archetype_final_code,
                file_name=f"archetype_{timestamp}.py",
                mime="text/x-python",
                use_container_width=True,
            )
        else:
            st.info("Archetype code not available")

    if pyspark_code or archetype_code:
        st.success(f"🎉 **Procesamiento completado exitosamente!**")
    else:
        st.error("❌ No se pudo generar el código final")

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
