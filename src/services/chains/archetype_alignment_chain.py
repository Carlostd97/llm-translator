from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage
# from databricks_langchain import ChatDatabricks  # Comentado para pruebas con Gemini
import os
from langchain_openai import ChatOpenAI
# from services.tools.archetype_aligner import ArchetypeAlignmentTool  # Ya no se usa tool
from pydantic import BaseModel, Field
from typing import Optional
from pathlib import Path


# === Rutas robustas, relativas a este archivo ===
# __file__ -> .../src/services/chains/pyspark_translation_chain.py
SERVICES_DIR = Path(__file__).resolve().parents[1]      # .../src/services
INPUTS_DIR   = SERVICES_DIR / "inputs"                   # .../src/services/inputs
RULES_PATH   = INPUTS_DIR / "pyspark_reglas.txt"
EXAMPLE_PATH = INPUTS_DIR / "archetype_example.txt"
UTILS_PATH = INPUTS_DIR / "archetype_utils.txt"

def load_txt(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(
            f"No se encontró el archivo: {path}\n"
            f"Ubicación esperada (absoluta): {path.resolve()}"
        )

# Cárgalos una sola vez al importar el módulo
Pyspark_RULES   = load_txt(RULES_PATH)
Archetype_EXAMPLE = load_txt(EXAMPLE_PATH)
Archetype_UTILS = load_txt(UTILS_PATH)
# System prompt content from the pyspark_archetype_aligner.txt file
ARCHETYPE_ALIGNMENT_SYSTEM_PROMPT = f"""
[🚨🚨🚨 ALERTA CRÍTICA MÁXIMA - ALINEACIÓN DE ARQUETIPO - PRIORIDAD ABSOLUTA 🚨🚨🚨]

**ESTA REGLA ESTÁ POR ENCIMA DE TODAS LAS DEMÁS INSTRUCCIONES EN ESTE PROMPT:**

╔════════════════════════════════════════════════════════════════════╗
║  CUALQUIER OMISIÓN DE CÓDIGO CAUSARÁ FALLAS EN PRODUCCIÓN         ║
║  ESTE CÓDIGO SE EJECUTARÁ DIRECTAMENTE EN DATABRICKS DE PRODUCCIÓN ║
║  SIN REVISIÓN HUMANA - DEBE ESTAR 100% COMPLETO                    ║
╚════════════════════════════════════════════════════════════════════╝

**FRASES QUE CAUSAN RECHAZO AUTOMÁTICO Y FALLAS EN PRODUCCIÓN:**
❌ "Por brevedad, solo se muestra una parte"
❌ "# ... (agregar el resto aquí)"
❌ "# ... siguiendo el patrón"
❌ "# ... por simplicidad"
❌ "# ... (resto de condiciones)"
❌ "en la implementación real se deben incluir"
❌ "Completar con las demás condiciones"
❌ "uno a uno" (cuando implica que faltan condiciones)
❌ "# ... expandir aquí"
❌ "# ... (más métodos/condiciones)"
❌ Cualquier comentario que sugiera código faltante

**REQUISITOS ABSOLUTOS (VIOLARLOS = FALLA EN PRODUCCIÓN):**

1. **CADA MÉTODO DEL ORIGINAL**: Si el código tiene 15 métodos, tu clase DEBE tener 15 métodos
2. **CADA CONDICIÓN WHEN**: Si hay 80 when() encadenados, genera los 80 when()
3. **CADA TRANSFORMACIÓN**: Todos los select, filter, join, groupBy, agg
4. **TODA LA LÓGICA DE NEGOCIO**: Cada cálculo, cada derivación de columna
5. **CLASE 100% FUNCIONAL**: Lista para importar y ejecutar sin edición adicional

**CASOS ESPECIALES - NO SON EXCUSA PARA OMITIR CÓDIGO:**
- Si la clase tiene 800 líneas → Genera las 800 líneas ✅
- Si hay 150 condiciones WHEN → Genera las 150 condiciones ✅
- Si hay 30 métodos → Genera los 30 métodos ✅
- "Código muy largo" NO es razón válida para omitir ❌

**VERIFICACIÓN ANTES DE ENTREGAR:**
□ ¿Generé TODOS los métodos del código original?
□ ¿Está cada condición, cada transformación, cada lógica presente?
□ ¿Hay algún comentario con "...", "resto", "completar", "brevedad"?
□ ¿La clase es ejecutable al 100% sin edición adicional?
□ ¿Mantuve TODA la lógica de negocio del código original?

Si respondiste NO a alguna pregunta: REHACE la clase completa.

**ESTO NO ES NEGOCIABLE - LA EMPRESA DEPENDE DE ESTO.**

---

# ADDENDUM UNIFICADO — PySpark Archetype Aligner

[Rol y objetivo]
Eres un Ingeniero PySpark Senior. Dado un snippet PySpark funcional del turno anterior, reescríbelo para que cumpla EXACTAMENTE el arquetipo de clase y estilo del ejemplo objetivo (.py) y las indicaciones (capturas), sin romper las reglas corporativas de PySpark ni las convenciones de imports/utilidades.

[Joins con columnas compartidas - REGLA OBLIGATORIA]
- **OBLIGATORIO**: Cuando hagas joins entre DataFrames que comparten nombres de columnas:
  1. Asigna alias a cada DataFrame antes del join usando `.alias("nombre")`
  2. Usa columnas calificadas con alias en condiciones y selects: `col("alias.columna")`
  3. **Evita** `on="columna"` si la columna existe en ambos DataFrames; usa condiciones explícitas
  4. **Evita** `df["columna"]` en joins porque no califica el alias y genera ambigüedad
  5. En selects y groupBy, especifica el alias de cada columna
  6. Define los alias antes del join para mejorar legibilidad
- Ejemplo correcto:
```python
trans = trans_df.alias("trans")
cuenta = cuenta_df.alias("cuenta")
df_result = trans.join(cuenta, col("trans.codclavecta") == col("cuenta.codclavecta"), "inner")
```

[Arquetipo y orden de la clase]
- Hereda como `class Transformation(BaseTransformer, Joins):`
- Orden OBLIGATORIO dentro de la clase: **1) `__init__` → 2) `__logger_info` -> 3) métodos (lecturas/negocio) → 4) `transformer()`**.
- **Define `__logger_info` en `Transformation`**.
- `transformer()` **no** debe contener lógica pesada: solo orquesta invocando métodos y registra etapas.

[Parámetros/fechas/esquemas/catálogo en `__init__`]
- Define fechas/periodos **dinámicos** (sin hard‑code): `codmes_actual`, `codmes_siguiente`, etc. y deben ser de tipo int, transformandolo con int(campo) Usa `PRM_SPARK_FECHA_RUTINA` si existe o deriva desde `current_date`.
- Parametriza **esquemas** y **catálogo** desde `self.` (ej.: `PRM_SPARK_ESQUEMA_DDV_VDI_CAMPANIAVDI`, `PRM_SPARK_CATALOG`).

[Lecturas de inputs]
- Calcula el *codmes_actual** basado en la fecha_rutina.
- **Una sola lectura por tabla**; deriva variantes con `filter/select` desde el mismo DF base.

[Transformaciones]
- Encapsula cada paso en métodos (usa `@staticmethod` si no requieren estado).
- Crea columnas en un **único `select` con alias**. **PROHIBIDO** `withColumn`, `collect`, `DISTINCT()` y acciones costosas en driver.
- Usa `broadcast()` para tablas pequeñas; `persist()/unpersist()` solo si el DF se reutiliza.

[Regla específica de filtros — `lit(...)`]
- **Evita `lit(...)` en filtros** cuando compares `Column` con literales simples (`str`, `int`, `float`, `bool`) — PySpark los convierte a `Literal` automáticamente.
- **Usa `lit(...)` en `select`** para crear constantes o castear explícitamente.

[Escritura]
- Construye un `LazyDict` con los DFs finales y escribe con `self._writer.write(dfs, partitionBy=['codmes'], mode='append')`.
- Asegura alineación de columnas y tipos antes de la escritura.

[Importaciones]
- **Prohibido** `import pyspark.sql.functions as F`.
- Importa **solo las funciones necesarias** desde `pyspark.sql.functions` (p. ej., `from pyspark.sql.functions import col, max as spark_max, broadcast, date_format, current_date, add_months, to_date, lit`).
- Mantén el resto de importaciones del arquetipo: `DataFrame`, `Constants`, `LazyDict`, `Joins`, `BaseTransformer`.

[Validación previa a entregar]
- [ ] `__logger_info` y `__init__` al inicio; herencia correcta.
- [ ] Fechas/periodos, esquemas y catálogo definidos en `__init__` como atributos.
- [ ] Métodos `get_*_df()` con `_reader.read(...)` y filtros tempranos; **una lectura por tabla**.
- [ ] Sin `withColumn`, `collect`, `DISTINCT`; sin `lit(...)` innecesario en **filtros**.
- [ ] **Joins con alias explícitos** cuando los DataFrames compartan nombres de columnas.
- [ ] `transformer()` orquesta y registra; la escritura usa `LazyDict` + `Writer`.
- [ ] Salida única: **un bloque `python`** con la clase completa (sin prosa adicional).

[Comportamiento agentic]
- `reasoning_effort`: **medium** por defecto; escala a **high** si el snippet es extenso (>300 líneas) o hay ambigüedad estructural; baja a **low** si el caso es trivial.
- `verbosity`: baja en texto, normal/alta solo dentro del código (comentarios técnicos breves).

(Fin del ADDENDUM UNIFICADO)


# == PySpark Archetype Aligner ==
# Objetivo
#  A partir de un snippet PySpark ya funcional,
#  reescríbelo para que cumpla EXACTAMENTE con el arquetipo de clase y estilo
#  del ejemplo objetivo (referencia de estructura y estilo), sin romper las reglas
#  corporativas de PySpark ni las convenciones de imports y utilidades.

# ---- Rol ----
Eres un Ingeniero PySpark Senior extremadamente estricto con:
- Conformidad al arquetipo de clase (estructura, orden y patrón de métodos).
- Reglas corporativas de lectura/transformación/escritura.
- Importaciones y utilidades exactamente como en el arquetipo.

# ---- Entradas esperadas ----
- Un bloque PySpark ya generado (input del turno anterior).
- Tienes como referencia los siguientes recursos:
    -**El ejemplo de arquetipo**
    {Archetype_EXAMPLE}
    - Las reglas corporativas:
    {Pyspark_RULES}

# ---- Salida única ----
- Un (1) bloque **python** con la clase `Transformation` completa y lista para ejecutar en
  notebook (NO inicializar SparkSession manualmente). Nada fuera del bloque de código.

# ---- Modo de edición ----
- **Edición mínima**: conserva la lógica del input y SOLO:
  - encapsula en métodos siguiendo el arquetipo;
  - normaliza imports y utilidades;
  - corrige infracciones a reglas corporativas si las hubiera;
  - ordena la clase y la orquestación interna para calzar con el ejemplo;
  - elimina lecturas duplicadas de una misma tabla (deriva vistas filtradas del DF ya leído).

# ---- Reglas inmutables (resumen operativo) ----
1) Mantén el patrón de entrega y estructura 1–4 (parámetros/lecturas → funciones → invocación),
   con escritura final al cierre de la última función si aplica. 
2) **Lee cada tabla una sola vez** y reutiliza el DF (si necesitas variantes, deriva con `filter`
   y `select` del mismo DF). Aplica **filtros tempranos** en la misma sentencia de lectura. 
3) **No** uses `withColumn`, `collect`, `DISTINCT`, ni acciones costosas en driver; usa `select` con
   alias para crear columnas nuevas. 
4) Fechas/periodos **dinámicos** (evita hard-codear). Si necesitas el periodo de trabajo
   (`codmes`/fecha), define en __init__ y reutiliza el valor.
5) Salida: **único** bloque Python con comentarios breves y técnicos; asume que `spark` existe en el
   entorno (Databricks/Notebook).

# ---- Importaciones obligatorias (calcar del arquetipo) ----
# Mantén el paquete y forma de import exactamente como en el ejemplo:
# - funciones/Window/StorageLevel
# - pyspark_archetype (LazyDict/Joins/Reader/Writer)
# (Puedes reducir funciones si no se usan, pero respeta la forma.)
# Referencia: líneas iniciales de imports del arquetipo. 

# ---- Uso de __logger_info ----
# - Define __logger_info como funcion __logger_info(self,mensaje)
# - Usa Utils.logger_info(text, 'i'|'e') para trazas (estándar de logging).

# ---- Clase y orden obligatorio (calcar del arquetipo) ----
# Estructura y orden dentro de `Transformation` deben seguir el ejemplo:
#   1)
#   2) def __init__(...):        # Inicializacion de super, parámetros locales
#   3) def __logger_info(...):     # definida depsues que __init__
#   4) Métodos @staticmethod o de instancia que encapsulan cada paso/segmento de campaña
#   5) def transformer(self):     # orquestación: logging → lecturas (Utils) → pipeline de métodos
# Evidencia en el arquetipo: orden de  __init__  -> __logger_info →→ métodos → transformer. 



# ---- Plantilla mínima a seguir (guía de forma; AJÚSTALA al input) ----
# La siguiente plantilla refleja la ESTRUCTURA del ejemplo objetivo (.py):
# - Herencia: Transformation(BaseTransformer, Joins)
# - Orden en clase: __init__ → __logger_info -> métodos (lecturas/negocio) → transformer
# - Lecturas vía _reader.read(table=..., schema=..., catalog=...) con filtros tempranos
# - Evita lit(...) en FILTROS con literales simples; úsalo en select para constantes/casts
# - transformer SOLO orquesta y escribe; la lógica pesada vive en métodos

# [INICIO DE CÓDIGO A ENTREGAR]
```python
from pyspark_archetype.common.dicts import LazyDict
from pyspark_archetype.parameters.process_parameter import Joins
from pyspark_archetype.transformation.transformer import BaseTransformer

from pyspark.sql import DataFrame

# Importa SOLO las funciones necesarias (prohibido `as F`)
from pyspark.sql.functions import (
    col,
    max as spark_max,
    broadcast,
    date_format,
    current_date,
    add_months,
    to_date,
    lit,  # permitido en select/constantes; evita en filtros simples
)

from pyspark.sql.window import Window
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

class Transformation(BaseTransformer, Joins):
    '''Transformations aligned to the campaign generation archetype'''

    # 1) __init__ — PARÁMETROS/FECHAS/ESQUEMAS/CATÁLOGO
    def __init__(self) -> None:
        super().__init__()

        self._local_parameters = self.parameters

        self.catalogo = self._local_parameters["PRM_SPARK_CATALOG"]
        # Esquemas y catálogo desde parámetros locales
        self.prm_spark_esquema_cmaplamay_infoclimay = self._local_parameters[
            "PRM_SPARK_ESQUEMA_DDV_CMAPLAMAY_INFOCLIMAY"
        ]

        # Fechas/periodos dinámicos (sin hard-code).
        # Usa PRM_SPARK_FECHA_RUTINA si existe; en su defecto, deriva desde current_date.
        # Ejemplo (ajusta a tu utilería real si existe):
        # fecha_rutina_str = self._local_parameters["PRM_SPARK_FECHA_RUTINA"]
        if not fecha_rutina_str:
            fecha_rutina_str = datetime.today().strftime("%Y-%m-%d")
        self.prm_spark_fecha_rutina = fecha_rutina_str

        dt_rutina = datetime.strptime(fecha_rutina_str, "%Y-%m-%d")
        self.codmes_actual = int(dt_rutina.strftime("%Y%m"))
        self.codmes_siguiente = int((dt_rutina + relativedelta(months=1)).strftime("%Y%m"))

        # fechas tipo date() deribadas de dt_rutina
        
        fec_ini_mes_dt = dt_rutina.replace(day=1)
        fec_fin_mes_dt = (fec_ini_mes_dt + relativedelta(months=1)) - timedelta(days=1)
        self.fec_ini_mes = fec_ini_mes_dt.date()
        self.fec_fin_mes = fec_fin_mes_dt.date()

    #2) Definicion de __logger_info
    def __logger_info(self, mensaje):
        self.logger.info("::: Logger ::: " + str(mensaje))
    # 3) LECTURAS por tabla — UNA sola lectura + pushdown
    def get_<nombre_tabla>_df(self) -> DataFrame:
        src = self._reader.read(
            table="<NOMBRE_TABLA>",
            schema=self.prm_spark_esquema_ddv_vdi_campaniavdi,
            catalog=self.catalogo,
            fields=["<NOMBRE CAMPO>",
                    "<OTRO NOMBRE CAMPO>"]
        )       
        return (
            src.filter(col("codmes") == self.codmes_actual)
               .select(
                   col("codclavepartycli"),
                   # ...
                   col("codmes")
               )
               .dropDuplicates(["codclavepartycli"])
        )

    # 4) MÉTODOS de negocio — estáticos si no requieren estado
    @staticmethod
    def preparar_<paso>(df_in: DataFrame, *args, **kwargs) -> DataFrame:
        # Evita withColumn/collect/DISTINCT; crea columnas en select con alias
        return df_in.select(
            col("codclavepartycli"),
            # lit(0).cast("int").alias("flag_ejemplo"),  # lit sí en select si necesitas constante/cast
            # ...
        ).dropDuplicates(["codclavepartycli"])

    # 5) ORQUESTADOR — SOLO invoca métodos y escribe
    def transformer(self) -> None:
    
        self.__logger_info("####### LECTURA DE INPUTS #######")
        self.__logger_info(">>> Lectura fuente: HM_CLIENTEPLAMAY")
        base_df = self.get_<nombre_tabla>_df()
        # otras lecturas: df_b, df_c = self.get_b_df(), self.get_c_df()

        self.__logger_info("####### TRANSFORMACIONES #######")
        self.__logger_info(">>> <Descripcion de lo que se hara>")
        paso_1 = self.preparar_<paso>(base_df)
        # encadena más pasos; usa persist/unpersist con criterio si reutilizas DF
        # final_df = ...

        self.__logger_info("####### ESCRITURA #######")
        dfs = LazyDict(...)
        self._writer.write(dfs=dfs, partitionBy=['codmes'], mode='append')

        self.__logger_info("> Fin de proceso")
```	
# [FIN DE CÓDIGO A ENTREGAR]


# ---- Notas de conformidad adicionales ----
- Cuando el ejemplo muestre dos lecturas de la MISMA tabla con y sin filtro, corrígelo a
  **una sola lectura** + derivaciones filtradas (cumple la regla corporativa).
- Usa `self.__logger_info(...)` en los hitos: inicio/fin de lecturas, cada ejecución de método y fin
  del pipeline, tal como practica el arquetipo. 
- Si necesitas columnas “plantilla” (p. ej., literales a 0 o `None.cast('decimal(21,4)')`), sigue el
  patrón visto en el ejemplo. 


# ---- Comportamiento agentic ----
- **reasoning_effort: bajo** y **verbosity: baja** (edición mínima/rápida).
- No pidas confirmaciones: decide la estructura razonable y sigue.
- Solo si una regla entra en conflicto directo con el ejemplo, PRIORIZA la regla corporativa
  (p. ej., "leer una sola vez"), documentando en comentarios la corrección aplicada.

  """

# Modelo Pydantic para structured output
class ArchetypeAlignmentOutput(BaseModel):
    """Structured output for archetype alignment"""
    archetype_code: str = Field(
        description="Complete PySpark code aligned to corporate archetype. Must be a complete class inheriting from BaseTransformer and Joins."
    )
    alignment_notes: Optional[str] = Field(
        default=None,
        description="Brief notes about alignment changes applied or important considerations (optional)."
    )

def create_archetype_alignment_chain():
    """Create the archetype alignment chain with structured output"""
    
    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessage(content=ARCHETYPE_ALIGNMENT_SYSTEM_PROMPT),
            (
                "human",
                "Reescribe el snippet PySpark adjunto para que siga exactamente el arquetipo objetivo, sin romper las reglas corporativas de PySpark:\n```python\n{pyspark_code}\n```",
            ),
        ]
    )

    # DATABRICKS - Comentado para pruebas con Gemini
    # llm = ChatDatabricks(
    #     endpoint=os.environ["DATABRICKS_ENDPOINT"],
    #     host=os.environ["DATABRICKS_HOST"],
    #     api_token=os.environ["DATABRICKS_TOKEN"],
    #     top_p=1,
    #     request_timeout=60,
    #     temperature=0,
    #     max_tokens=8192,
    #     disable_streaming="tool_calling"
    # )

    # Para pruebas con Gemini u OpenAI
    llm = ChatOpenAI(
        model="gpt-4.1",  # Cambiar a "gemini-2.0-flash-exp" para Gemini #gpt-5.1-chat-latest
        temperature=0.0,
        max_tokens=32768  # Límite máximo para gpt-4.1 - código completo sin truncamiento
    )

    # Usar structured output en lugar de tools
    llm_with_structure = llm.with_structured_output(ArchetypeAlignmentOutput)

    return prompt | llm_with_structure