# Flujo del Grafo LangGraph Simplificado

## Arquitectura Simplificada

El grafo ha sido optimizado siguiendo la recomendación de eliminar nodos intermedios redundantes:

```mermaid
graph TD
    START([START]) --> entry_point[Entry Point]
    entry_point --> complexity_evaluation[Complexity Chain]
    complexity_evaluation --> complexity_processor[Complexity Processor]
    
    complexity_processor --> route_complexity{File Type?}
    route_complexity -->|SQL File| sql_optimization[SQL Optimization Chain]
    route_complexity -->|PY File| pyspark_translation[PySpark Translation Chain]
    
    sql_optimization --> sql_optimization_processor[SQL Processor]
    sql_optimization_processor --> pyspark_translation
    
    pyspark_translation --> pyspark_translation_processor[PySpark Processor]
    pyspark_translation_processor --> END([END])
```

## Nodos del Grafo

### 1. Entry Point
- Valida entrada y muestra mensaje de bienvenida
- Configura estado inicial

### 2. Complexity Evaluation Chain
- **Invoca directamente** la herramienta ComplexityEvaluationTool
- Retorna AIMessage con tool_calls

### 3. Complexity Processor
- Usa `get_last_tool_id_and_args()` para extraer resultados
- Procesa y formatea la evaluación de complejidad
- Decide el siguiente paso según tipo de archivo

### 4. SQL Optimization Chain (Solo .sql)
- **Invoca directamente** la herramienta SQLOptimizationTool
- Retorna AIMessage con tool_calls

### 5. SQL Optimization Processor (Solo .sql)
- Extrae y procesa SQL optimizado
- Formatea resultados para el usuario

### 6. PySpark Translation Chain
- **Invoca directamente** la herramienta PySparkTranslationTool
- Retorna AIMessage con tool_calls

### 7. PySpark Translation Processor
- Extrae código PySpark final
- Prepara resultado completo para descarga

## Simplificaciones Aplicadas

### ❌ Eliminado: Nodos Tool Redundantes
```python
# ANTES (redundante)
workflow.add_edge("complexity_evaluation", "complexity_tool")
workflow.add_edge("complexity_tool", "complexity_processor")

# DESPUÉS (simplificado)
workflow.add_edge("complexity_evaluation", "complexity_processor")
```

### ✅ Beneficios de la Simplificación

1. **Menos Nodos**: 7 nodos vs 10 nodos originales
2. **Flujo Más Directo**: Chain → Processor directo
3. **Menos Complejidad**: Sin nodos intermedios innecesarios
4. **Mismo Resultado**: Funcionalidad idéntica

## Patrón de Integración

Cada par Chain + Processor sigue este patrón:

```python
# 1. Chain Node invoca herramienta
def chain_node(state):
    result = chain.invoke(input_data)  # Retorna AIMessage con tool_calls
    state["messages"].append(result)
    return state

# 2. Processor Node extrae y procesa
def processor_node(state):
    tool_call_id, tool_data = get_last_tool_id_and_args(state)
    # Procesa tool_data...
    formatted_message = format_results(tool_data)
    state["messages"].append(AIMessage(content=formatted_message))
    return state
```

Este patrón es más eficiente y sigue las mejores prácticas de LangGraph.