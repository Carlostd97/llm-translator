# 🛡️ Lineage Guardian

**El guardián de tu trazabilidad column-level y table-level**

Aplicación Streamlit basada en LangGraph que analiza la trazabilidad de datos en pipelines Spark SQL y PySpark, generando mapeos detallados a nivel columna y tabla fuente.

## ✨ Características

- 🔍 **Trazabilidad Column-Level**: Mapeo detallado de cada columna final a sus orígenes
- 📊 **Trazabilidad Table-Level**: Identificación de tablas fuente con filtros y tipo de participación
- 🤖 **Análisis Inteligente**: Powered by GPT-4o-mini con prompts especializados
- 📥 **Export a Excel**: Archivo .xlsx con dos pestañas para fácil análisis
- 🌐 **Interfaz Moderna**: Streamlit con diseño corporativo azul/naranja
- 🐳 **Dockerizado**: Despliegue simple con docker-compose

## 🚀 Inicio Rápido

### 🐳 Opción 1: Docker (Recomendado)

```bash
# 1. Clonar repositorio
cd llm-scope-traceability-agent

# 2. Configurar variables de entorno
cp .env.template .env
# Editar .env con tu API key real de OpenAI

# 3. Ejecutar con Docker Compose
docker-compose up --build

# La aplicación estará disponible en http://localhost:8501
```

### 💻 Opción 2: Instalación Local

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar variables de entorno
export OPENAI_API_KEY="tu-clave-openai"

# 3. Ejecutar aplicación
cd src
streamlit run app.py
```

## 💻 Uso

### Interfaz Web

1. Abre http://localhost:8501
2. Sube dos archivos:
   - **SHOW CREATE TABLE**: Definición del esquema de la tabla destino (.txt o .sql)
   - **Script**: Código SQL o PySpark que genera la tabla (.txt, .sql, o .py)
3. (Opcional) Ingresa el nombre completo de la tabla
4. Haz clic en "🚀 Analizar Trazabilidad"
5. Ve el progreso en tiempo real (5 pasos)
6. Descarga el archivo Excel con los resultados

### Inputs Requeridos

**SHOW CREATE TABLE**: Definición del esquema de la tabla destino

```sql
CREATE TABLE catalog_lhcl_prod_bcp.schema.table_name (
  columna1 VARCHAR(90),
  columna2 INT,
  columna3 DECIMAL(31,14),
  ...
)
```

**Script**: Código que genera la tabla (SQL o PySpark)

- Puede ser Spark SQL con CTEs, JOINs, agregaciones
- Puede ser PySpark con transformaciones DataFrame
- Soporta código mixto (SQL embebido en PySpark)

### Output

Archivo Excel (`.xlsx`) con dos pestañas:

#### 1. Trazabilidad de Columnas

- Tabla Final
- Columna Final
- Tabla(s) Fuente
- Campo(s) Fuente
- Expresión de Transformación (completa, sin resumir)
- Tipo de Transformación
- Joins y Filtros
- Riesgos
- Notas

#### 2. Trazabilidad de Fuentes

- Tabla Fuente
- Alias
- Tipo de Participación (FROM, INNER JOIN, LEFT JOIN, etc.)
- Filtros (WHERE, ON conditions)
- Advertencias

## 📁 Estructura del Proyecto

```
llm-scope-traceability-agent/
├── src/
│   ├── app.py                      # 🌐 Aplicación Streamlit
│   ├── models/
│   │   └── lineage.py              # 📋 Modelos Pydantic
│   ├── services/
│   │   ├── states.py               # 🔄 Estado del grafo LangGraph
│   │   ├── chains/
│   │   │   └── lineage_chain.py    # 🔗 Chain con prompt embebido
│   │   ├── tools/
│   │   │   └── lineage_analyzer.py # 🛠️ Tool con structured output
│   │   └── graphs/
│   │       └── lineage_graph.py    # 🤖 Grafo LangGraph
│   └── utils/
│       ├── graph_utils.py          # 🔧 Utilidades del grafo
│       └── excel_generator.py      # 📊 Generador de Excel
├── reference_files/                # 📚 System prompt y ejemplos
│   ├── system_prompt_trazabilidad.txt
│   ├── ejemplo_showcreatetable.txt
│   ├── ejemplo_script_sparksql.txt
│   ├── ejemplo_script_pyspark.txt
│   ├── json_trazabilidad_columna.txt
│   └── json_trazabilidad_fuente.txt
├── requirements.txt                # 📦 Dependencias
├── Dockerfile                      # 🐳 Imagen Docker
├── docker-compose.yml              # 🐳 Orquestación
├── README.md                       # 📚 Esta documentación
├── CLAUDE.md                       # 🤖 Documentación técnica
└── GRAPH_FLOW.md                   # 📊 Diagrama del grafo
```

## 🤖 Arquitectura del Agente

El agente utiliza **LangGraph** con un flujo simplificado de 3 nodos:

1. **Entry Point**: Validación de inputs y mensaje de bienvenida
2. **Lineage Analysis**: Chain que invoca la herramienta con el prompt embebido
3. **Lineage Processor**: Extrae resultados y prepara output final

### System Prompt Embebido

El agente utiliza un system prompt especializado que define:

- Objetivo principal: trazabilidad column-level y table-level
- Metodología de análisis paso a paso
- Formato de salida JSON estructurado
- Ejemplos de referencia para guiar el nivel de detalle

### Modelo de IA

- **GPT-4o-mini**: Balance óptimo entre costo y calidad
- **Structured Output**: Tool con Pydantic schemas para garantizar formato
- **Temperature 0**: Resultados determinísticos y consistentes

## 🎨 Diseño de Interfaz

- **Paleta de Colores**: Azul corporativo (#1e3a8a, #3b82f6) + Naranja accent (#ea580c, #fb923c)
- **Tipografía**: Inter, Segoe UI (modern sans-serif)
- **Estilo**: Minimalista con gradientes sutiles
- **UX**: Carga de archivos drag-and-drop, progress bars, feedback visual

## 🐳 Comandos Docker

```bash
# Construir y ejecutar
docker-compose up --build

# Ejecutar en segundo plano
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar servicios
docker-compose down

# Reconstruir sin caché
docker-compose build --no-cache
```

## 📚 Documentación Adicional

- **[CLAUDE.md](CLAUDE.md)**: Documentación técnica completa para desarrollo
- **[GRAPH_FLOW.md](GRAPH_FLOW.md)**: Diagrama y explicación del flujo del grafo

## ⚙️ Configuración

### Variables de Entorno Requeridas

- `OPENAI_API_KEY`: API key de OpenAI (obligatoria)

### Archivos Soportados

- **SHOW CREATE TABLE**: `.txt`, `.sql`
- **Script**: `.txt`, `.sql`, `.py`

## 🔧 Desarrollo

### Requisitos

- Python 3.11+
- Docker & Docker Compose (opcional)
- OpenAI API Key

### Instalación para Desarrollo

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.template .env
# Editar .env con tu API key

# Ejecutar en modo desarrollo
cd src
streamlit run app.py
```

### Testing

El agente puede ser probado con los archivos de ejemplo en `reference_files/`:

- `ejemplo_showcreatetable.txt`: Esquema de tabla de ejemplo
- `ejemplo_script_sparksql.txt`: Script SQL de ejemplo
- `ejemplo_script_pyspark.txt`: Script PySpark de ejemplo

## 🤝 Contribuciones

Este proyecto sigue las mejores prácticas de LangGraph:

- Flujo simplificado Chain → Processor
- Structured outputs con Pydantic
- System prompts embebidos con ejemplos
- Manejo robusto de errores

## 📄 Licencia

Proyecto interno corporativo

## 🙏 Agradecimientos

- **LangGraph**: Framework para agentes de IA
- **OpenAI**: GPT-4o-mini
- **Streamlit**: Framework de aplicaciones web

---

**Lineage Guardian** 🛡️ - El guardián de tu trazabilidad column-level y table-level
