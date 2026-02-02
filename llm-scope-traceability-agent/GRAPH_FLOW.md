# Flujo del Grafo LangGraph - Lineage Guardian

## Arquitectura Simplificada

El grafo ha sido optimizado siguiendo las mejores prácticas de LangGraph, eliminando nodos redundantes y manteniendo un flujo directo de 3 nodos:

```mermaid
graph TD
    START([START]) --> entry_point[Entry Point]
    entry_point --> lineage_analysis[Lineage Analysis Chain]
    lineage_analysis --> lineage_processor[Lineage Processor]
    lineage_processor --> END([END])

    style entry_point fill:#3b82f6,color:#fff
    style lineage_analysis fill:#1e3a8a,color:#fff
    style lineage_processor fill:#ea580c,color:#fff
```

## Nodos del Grafo

### 1. Entry Point
**Función**: `entry_point(state: LineageState)`
**Propósito**: Validación de inputs y preparación del estado inicial

**Responsabilidades**:
- Validar que ambos inputs estén presentes:
  - `show_create_table`: Esquema de la tabla destino
  - `source_code`: Código SQL o PySpark que genera la tabla
- Validar que los contenidos no estén vacíos
- Inicializar el estado con metadata:
  - `table_name`: Nombre completo de la tabla (opcional)
  - `code_type`: Tipo de código ('sql' o 'pyspark')
  - `processing_metadata`: Información sobre tamaños de archivo
- Generar mensaje de bienvenida con detalles del procesamiento

**Output**: Estado actualizado con `current_step: "lineage_analysis"`

---

### 2. Lineage Analysis Chain
**Función**: `lineage_analysis_node(state: LineageState)`
**Propósito**: Invocar el agente de análisis de trazabilidad con sistema prompt embebido

**Responsabilidades**:
- Extraer inputs del estado:
  - `show_create_table`
  - `source_code`
  - `code_type`
  - `table_name`
- Invocar la chain con el system prompt embebido y ejemplos de referencia
- La chain invoca directamente `LineageAnalyzerTool` con:
  - System prompt de `reference_files/system_prompt_trazabilidad.txt`
  - Ejemplos de referencia inyectados vía Python format strings
  - Modelo GPT-4o-mini con temperature=0
- Retornar AIMessage con `tool_calls` conteniendo:
  - `TRAZABILIDAD_COLUMNA`: Lista de entradas column-level
  - `TRAZABILIDAD_FUENTE`: Lista de entradas table-level

**Output**: Estado con AIMessage añadido a `messages`, `waiting_for_response: True`

**Patrón de Tool Integration**:
```python
# La chain invoca el tool directamente
result = lineage_analysis_chain.invoke({
    "show_create_table": show_create_table,
    "source_code": source_code,
    "code_type": code_type,
    "table_name": table_name,
})
# result es un AIMessage con tool_calls
```

---

### 3. Lineage Processor
**Función**: `process_lineage_analysis_node(state: LineageState)`
**Propósito**: Extraer y procesar los resultados del análisis de trazabilidad

**Responsabilidades**:
- Usar `get_last_tool_id_and_args()` para extraer:
  - `tool_call_id`: ID de la llamada al tool
  - `tool_data`: Datos estructurados con `TRAZABILIDAD_COLUMNA` y `TRAZABILIDAD_FUENTE`
- Añadir `ToolMessage` de confirmación al estado
- Extraer y validar las listas de lineage:
  - `column_lineage`: Lista de mapeos column-level
  - `table_lineage`: Lista de mapeos table-level
- Formatear mensaje de resumen para el usuario:
  - Número de columnas analizadas
  - Número de tablas fuente identificadas
  - Confirmación de disponibilidad de Excel
- Actualizar estado con:
  - `column_lineage`
  - `table_lineage`
  - `lineage_json` (estructura completa para Excel)
  - `current_step: "completed"`
  - `final_result` (para uso posterior)

**Output**: Estado completado con todos los resultados listos para descarga

**Patrón de Extracción**:
```python
# Extraer tool call results
tool_call_id, tool_data = get_last_tool_id_and_args(state)

# Extraer datos estructurados
column_lineage = tool_data.get("TRAZABILIDAD_COLUMNA", [])
table_lineage = tool_data.get("TRAZABILIDAD_FUENTE", [])

# Confirmar con ToolMessage
state = add_tool_message_to_state(state, tool_call_id, "Success message")
```

---

## Flujo de Datos

### Estado de Entrada (Initial State)
```python
{
    "show_create_table": "CREATE TABLE ...",
    "source_code": "WITH CTE AS (...) SELECT ...",
    "code_type": "sql",  # o "pyspark"
    "table_name": "catalog.schema.table",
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
```

### Estado Intermedio (Después de Lineage Analysis)
```python
{
    ...inputs originales...,
    "messages": [
        AIMessage(content="🛡️ Lineage Guardian - Iniciando..."),
        AIMessage(content="...", tool_calls=[{
            "id": "call_abc123",
            "name": "LineageAnalyzerTool",
            "args": {
                "TRAZABILIDAD_COLUMNA": [...],
                "TRAZABILIDAD_FUENTE": [...],
            }
        }])
    ],
    "current_step": "lineage_analysis",
    "waiting_for_response": True,
}
```

### Estado Final (Después de Lineage Processor)
```python
{
    ...inputs originales...,
    "messages": [
        ...mensajes anteriores...,
        ToolMessage(content="Lineage analysis completed successfully", tool_call_id="call_abc123"),
        AIMessage(content="✅ Análisis de Trazabilidad Completado...")
    ],
    "column_lineage": [
        {
            "Tabla_Final": "...",
            "Columna_Final": "...",
            "Tablas_Fuente": [...],
            "Campos_Fuente": "...",
            "Expresion_de_Transformacion": "...",
            "Tipo_de_Transformacion": "...",
            "Joins_y_Filtros": "...",
            "Riesgos": "...",
            "Notas": ""
        },
        ...
    ],
    "table_lineage": [
        {
            "Tabla_Fuente": "...",
            "Alias": [...],
            "Tipo_de_Participacion": "...",
            "Filtros": "...",
            "Advertencias": ""
        },
        ...
    ],
    "lineage_json": {
        "TRAZABILIDAD_COLUMNA": [...],
        "TRAZABILIDAD_FUENTE": [...],
    },
    "current_step": "completed",
    "dialog_state": "completed",
    "final_result": {...},
}
```

---

## Simplificaciones Aplicadas

### ❌ Eliminado: Nodos Tool Redundantes

En una arquitectura tradicional, se podría tener:
```python
# PATRÓN TRADICIONAL (NO USADO)
workflow.add_edge("lineage_analysis", "lineage_tool")
workflow.add_edge("lineage_tool", "lineage_processor")
```

### ✅ Patrón Simplificado Implementado

En cambio, usamos:
```python
# PATRÓN SIMPLIFICADO (USADO)
workflow.add_edge("lineage_analysis", "lineage_processor")
```

**Razón**: La chain invoca el tool directamente y retorna un AIMessage con `tool_calls`. El processor extrae estos resultados usando `get_last_tool_id_and_args()`.

---

## Beneficios de la Simplificación

1. **Menos Nodos**: 3 nodos vs potencialmente 5+ nodos en arquitecturas más complejas
2. **Flujo Más Directo**: Chain → Processor sin nodos intermedios
3. **Menos Complejidad**: Sin lógica de routing compleja entre nodos
4. **Mismo Resultado**: Funcionalidad idéntica con código más limpio
5. **Mejor Mantenibilidad**: Menos puntos de falla, más fácil de debuggear

---

## Patrón de Integración Chain + Tool + Processor

Cada componente tiene un rol claro:

### 1. Chain (`lineage_chain.py`)
```python
def create_lineage_analysis_chain():
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    model_with_tools = model.bind_tools([LineageAnalyzerTool], tool_choice="required")

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),  # Embebido desde reference_files/
        ("system", f"""Ejemplos: {EXAMPLES}"""),  # Inyectados vía format
        ("human", """Analiza: {show_create_table} y {source_code}"""),
    ])

    return prompt | model_with_tools
```

### 2. Tool (`lineage_analyzer.py`)
```python
@tool(args_schema=LineageAnalysisOutput)
def LineageAnalyzerTool(
    TRAZABILIDAD_COLUMNA: List[Dict[str, Any]],
    TRAZABILIDAD_FUENTE: List[Dict[str, Any]],
) -> str:
    """Structured output tool for lineage analysis"""
    return json.dumps({
        "TRAZABILIDAD_COLUMNA": TRAZABILIDAD_COLUMNA,
        "TRAZABILIDAD_FUENTE": TRAZABILIDAD_FUENTE,
    })
```

### 3. Processor (`lineage_analyzer.py`)
```python
def process_lineage_analysis_node(state: Dict[str, Any]):
    # Extraer resultados
    tool_call_id, tool_data = get_last_tool_id_and_args(state)

    # Procesar datos
    column_lineage = tool_data.get("TRAZABILIDAD_COLUMNA", [])
    table_lineage = tool_data.get("TRAZABILIDAD_FUENTE", [])

    # Actualizar estado
    state.update({
        "column_lineage": column_lineage,
        "table_lineage": table_lineage,
        "current_step": "completed",
    })
    return state
```

---

## Routing y Control de Flujo

### Routing Simple
```python
def route_after_lineage_analysis(state: LineageState) -> str:
    """Siempre termina después del processor"""
    return END
```

No hay routing complejo porque el flujo es lineal:
- Entry Point → siempre va a Lineage Analysis
- Lineage Analysis → siempre va a Lineage Processor
- Lineage Processor → siempre va a END

---

## Manejo de Errores

El grafo maneja errores en dos niveles:

### 1. Validación en Entry Point
```python
if not show_create_table.strip() or not source_code.strip():
    return {
        "messages": [AIMessage(content="❌ Error: Se requieren ambos inputs")],
        "current_step": "error",
        "error_message": "Missing required inputs",
    }
```

### 2. Try-Catch en Lineage Analysis
```python
try:
    result = lineage_analysis_chain.invoke(...)
    # Procesamiento normal
except Exception as e:
    logger.error(f"Error in lineage analysis: {e}")
    return {
        "messages": [AIMessage(content=f"❌ Error: {str(e)}")],
        "current_step": "error",
        "error_message": str(e),
    }
```

---

## Integración con Streamlit

El grafo es invocado desde `src/app.py`:

```python
# Inicializar estado
initial_state = {
    "show_create_table": request.show_create_table,
    "source_code": request.source_code,
    "code_type": request.code_type,
    "table_name": request.table_name,
    # ... otros campos ...
}

# Ejecutar grafo con progress bar
result = lineage_guardian_graph.invoke(initial_state)

# Verificar errores
if result.get("current_step") == "error":
    raise Exception(result.get("error_message"))

# Generar Excel
excel_data = generate_lineage_excel(result["lineage_json"])
```

---

## Métricas de Performance

El grafo es altamente eficiente:

- **Nodos**: 3 (mínimo posible)
- **Llamadas a LLM**: 1 (GPT-4o-mini)
- **Structured Output**: Garantizado por Pydantic
- **Tiempo promedio**: ~10-30 segundos (depende del tamaño del código)
- **Costo**: Bajo (GPT-4o-mini es muy económico)

---

## Diagrama de Secuencia

```
Usuario → Streamlit
    |
    | Upload files + Click "Analizar"
    ↓
Streamlit → LangGraph.invoke(initial_state)
    |
    | Entry Point: Validación
    ↓
Entry Point → Lineage Analysis Chain
    |
    | Prompt + System Prompt + Ejemplos → GPT-4o-mini
    ↓
GPT-4o-mini → LineageAnalyzerTool (structured output)
    |
    | Return: TRAZABILIDAD_COLUMNA + TRAZABILIDAD_FUENTE
    ↓
Lineage Processor → Extract results
    |
    | Formatear y almacenar en estado
    ↓
LangGraph → Return final_state
    |
    ↓
Streamlit → generate_lineage_excel(lineage_json)
    |
    | pandas + openpyxl
    ↓
Usuario → Download Excel
```

---

## Conclusión

Este flujo simplificado de 3 nodos representa las mejores prácticas de LangGraph:

✅ **Minimalismo**: Solo los nodos esenciales
✅ **Claridad**: Cada nodo tiene un propósito único y claro
✅ **Eficiencia**: Una sola llamada a LLM con structured output
✅ **Mantenibilidad**: Código limpio y fácil de debuggear
✅ **Robustez**: Manejo de errores en cada nivel
✅ **Escalabilidad**: Fácil de extender si se necesitan nuevas funcionalidades

Este patrón es replicable para otros agentes de análisis que requieran:
- Inputs múltiples (ej: esquema + código)
- Análisis complejo con contexto embebido (system prompt + ejemplos)
- Output estructurado (JSON con formato garantizado)
- Interfaz de usuario moderna (Streamlit)
- Deployment containerizado (Docker)
