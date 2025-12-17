# 🚀 SQL to PySpark Translator

Aplicación Streamlit basada en LangGraph que convierte consultas SQL a código PySpark optimizado siguiendo estándares corporativos.

## ✨ Características

- 📊 **Evaluación de Complejidad**: Análisis automático de métricas SQL/PySpark
- 🔧 **Optimización SQL**: Aplicación de mejores prácticas para Databricks
- ⚡ **Traducción PySpark**: Conversión y refactorización con estándares corporativos
- 🌐 **Interfaz Web**: Streamlit intuitivo con carga de archivos y descarga
- 📱 **Procesamiento en Tiempo Real**: Barras de progreso y resultados interactivos

## 🚀 Inicio Rápido

### 🐳 Opción 1: Docker (Recomendado)

```bash
# 1. Clonar repositorio
git clone <repo-url>
cd llm-translate-sql-pyspark-agent

# 2. Configurar variables de entorno
cp .env.template .env
# Editar .env con tus API keys reales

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
# export GOOGLE_API_KEY="tu-clave-google"  # Ya no se necesita - todos los agentes usan OpenAI

# 3. Ejecutar aplicación
cd src
streamlit run app.py
```

## 💻 Uso

### Interfaz Web
1. Abre http://localhost:8501
2. Sube tu archivo .sql o .py
3. (Opcional) Ingresa tu email  
4. Haz clic en "🚀 Procesar Archivo"
5. Ve los resultados en tiempo real
6. Descarga el archivo .py final

### Archivo de Prueba
Puedes usar el archivo `sample_query.sql` incluido para probar la aplicación.

## 📁 Estructura del Proyecto

```
llm-translate-sql-pyspark-agent/
├── src/
│   ├── app.py                     # 🌐 Aplicación Streamlit
│   ├── services/graphs/           # 🤖 Agentes LangGraph
│   ├── services/chains/           # 🔗 Cadenas de IA
│   └── services/tools/            # 🛠️ Herramientas de procesamiento
├── sample_query.sql               # 📄 Consulta de ejemplo
├── requirements.txt               # 📦 Dependencias
└── README.md                      # 📚 Esta documentación
```

## 🤖 Agentes IA

1. **Evaluador de Complejidad** (GPT-4o-mini)
   - Analiza fuentes, joins, subconsultas, agregaciones
   - Clasifica: SIMPLE, INTERMEDIO, COMPLEJO

2. **Optimizador SQL** (GPT-4o-mini)
   - CTEs, predicate pushdown
   - DISTINCT → GROUP BY
   - Reordenamiento de JOINs

3. **Traductor PySpark** (GPT-4o-mini)
   - Conversión SQL → PySpark
   - Refactorización de código existente
   - Estándares corporativos

## 📋 Ejemplos

### Entrada SQL
```sql
SELECT DISTINCT col1, col2 
FROM table1 t1
JOIN table2 t2 ON t1.id = t2.id
WHERE t1.date > '2024-01-01'
```

### Salida PySpark
```python
from pyspark.sql import functions as F

def process_data():
    # Lectura con filtros tempranos
    df1 = spark.read.table("catalog_lhcl_prod_bcp.table1") \
        .filter(F.col("date") > "2024-01-01")
    
    df2 = spark.read.table("catalog_lhcl_prod_bcp.table2")
    
    # JOIN optimizado
    result = df1.join(df2, "id", "inner") \
        .select("col1", "col2") \
        .dropDuplicates(subset=["col1", "col2"])
    
    return result

# Ejecutar proceso
process_data()
```

## 🔧 Configuración

### Variables de Entorno Requeridas
- `OPENAI_API_KEY`: Para evaluación de complejidad y optimización SQL
- Solo se requiere `OPENAI_API_KEY`: Todos los agentes ahora usan OpenAI GPT-4o-mini

### Archivos Soportados
- `.sql` - Consultas SQL para optimización y traducción
- `.py` - Scripts PySpark para refactorización

## 📚 Documentación

Ver `CLAUDE.md` para documentación técnica completa incluyendo:
- Arquitectura detallada
- Patrones de desarrollo
- Guías de troubleshooting
- Estándares corporativos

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

## ⚡ Características Avanzadas

- **Progreso en Tiempo Real**: Visualización del procesamiento
- **Descarga Automática**: Archivos .py con timestamp y metadatos
- **Validación Robusta**: Verificación de tipos de archivo y contenido
- **Manejo de Errores**: Mensajes claros y recuperación de fallos
- **Conservación de Contexto**: Historial completo de procesamiento
- **Contenedorización**: Docker para desarrollo y despliegue simplificado