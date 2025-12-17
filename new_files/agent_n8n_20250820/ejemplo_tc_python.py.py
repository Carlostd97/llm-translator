from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import *

# Lectura de tablas fuente
base_tc_campania = spark.read.table("catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.hm_basecuentatarjetacreditocampaniaconsumovdi")
base_tc_campania_ext = spark.read.table("catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.hm_basecuentatarjetacreditocampaniaconsumoextensionvdi")
cuentas_tc = spark.read.table("catalog_lhcl_prod_bcp.bcp_udv_int_vu.m_cuentatarjetacredito")
deudor_sbs = spark.read.table("catalog_lhcl_prod_bcp.bcp_udv_int_vu.h_deudorsbsdetalle")
des_producto_campania = spark.read.table("catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.md_desproductocampaniavdi")

# Constantes
cod_mes = 202507
cod_mes_siguiente = cod_mes + 1

# ----- Base Campaña Qore -------
# Obtener la fecha máxima de rutina para cuentas TC
max_fec_rutina = cuentas_tc.select(F.max("fecrutina")).first()[0]

# Filtrar cuentas TC para productos Qore
cuentas_tc_qore = cuentas_tc.filter(
    (F.col("codproducto").isin("TCRLY1", "TCRLY2", "TCRLY3")) &
    (F.col("fecrutina") == max_fec_rutina)
).select("codclavecta")

# Generar base Transversal Qore
transversal_qore = base_tc_campania.filter(
    (F.col("flgclipd") == "N") &
    (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
    (F.col("destipmarcatarjeta") == "VISA") &
    (~F.col("codsubsegmento").isin("P1N", "P1E")) &
    (F.col("codmes") == cod_mes)
).join(
    cuentas_tc_qore,
    "codclavecta",
    "inner"
).select("codclavepartycli").dropDuplicates()

# ----- Base de Beneficios AMEX -------
# Clientes con una sola TC
clientes_1_tc = base_tc_campania.filter(
    (F.col("flgclipd") == "N") &
    (F.col("codmes") == cod_mes)
).groupBy("codclavepartycli").agg(
    F.count(F.lit(1)).alias("ctd_tcs")
).filter(F.col("ctd_tcs") == 1).select("codclavepartycli")

# Base beneficios AMEX
base_beneficios_amex = base_tc_campania.filter(
    (F.col("flgclipd") == "N") &
    (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
    (F.col("destipconsumotarjetacreditovdiajustado") == "ACTIVO") &
    (F.col("destipmarcatarjeta") == "AMEX") &
    (F.col("codsubsegmento").isin("X1N", "X1E", "LEN", "LEE")) &
    (F.col("destipbeneficiotarjetacreditopri").isin("PLATINUM", "SIGNATURE")) &
    (F.col("codmes") == cod_mes)
).join(
    clientes_1_tc,
    "codclavepartycli",
    "inner"
).select("codclavepartycli").dropDuplicates()

# ----- Bases de PDM -------
# Función para crear vistas de deuda por mes
def crear_vista_deuda(fecha_inicio, fecha_fin):
    return deudor_sbs.filter(
        (F.col("fecrutina").between(fecha_inicio, fecha_fin)) &
        (F.col("tipcredito").isin("RE", "MI", "PE")) &
        (F.col("codctacontablesbs").isin(
            "14210302020000", "14260302020000", "14250302020000", "14160302020000",
            "14150202020000", "14110202020000", "14210202020000", "14150302020000",
            "14110302020000", "14160202020000", "14250202020000", "14260202020000"
        ))
    ).groupBy("codclavepartycli").agg(
        F.round(
            (F.sum(F.when(F.col("codempsistemafinanciero") == "00001", F.col("mtodeudasol")).otherwise(0)) / 
             F.sum("mtodeudasol")) * 100,
            2
        ).alias("porc_bcp")
    )

# Crear vistas de deuda para diferentes meses
vista_abril = crear_vista_deuda("2025-07-01", "2025-07-24")
vista_marzo = crear_vista_deuda("2025-06-01", "2025-06-30")
vista_feb = crear_vista_deuda("2025-05-01", "2025-05-31")
vista_enero = crear_vista_deuda("2025-04-01", "2025-04-30")

# Función para crear base de resultados PDM
def crear_resultados_pdm(subsegmentos, destipmarcatarjeta_filter, tipprogramabeneficio_filter=None):
    # Base para unir con vistas de deuda
    base_join = base_tc_campania_ext.filter(
        (F.col("flgclipd") == "N") &
        (F.col("destipconsumotarjetacreditovdiajustado") == "ACTIVO") &
        (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
        (F.col("codsubsegmento").isin(subsegmentos)) &
        (F.col("codmes") == cod_mes) &
        (F.col("ctdmesaperturaprimeratarjetaactiva") > 6)
    )
    
    # Aplicar filtro adicional de marca tarjeta y programa beneficio si corresponde
    if tipprogramabeneficio_filter:
        base_join = base_join.filter(
            (F.col("destipmarcatarjeta") == destipmarcatarjeta_filter) &
            (F.col("tipprogramabeneficio") == tipprogramabeneficio_filter)
        )
    else:
        base_join = base_join.filter(F.col("destipmarcatarjeta") == destipmarcatarjeta_filter)
    
    # Unir con vistas de deuda
    resultados = base_join.select("codclavepartycli", "dessubsegmento").join(
        vista_abril.select("codclavepartycli", F.col("porc_bcp").alias("ultimo_sow")),
        "codclavepartycli",
        "left"
    ).join(
        vista_marzo.select("codclavepartycli", F.col("porc_bcp").alias("mar")),
        "codclavepartycli",
        "left"
    ).join(
        vista_feb.select("codclavepartycli", F.col("porc_bcp").alias("feb")),
        "codclavepartycli",
        "left"
    ).join(
        vista_enero.select("codclavepartycli", F.col("porc_bcp").alias("ene")),
        "codclavepartycli",
        "left"
    )
    
    # Calcular promedios y aplicar filtros
    return resultados.withColumn(
        "prom_3um", 
        (F.col("mar") + F.col("feb") + F.col("ene")) / 3
    ).filter(
        F.col("prom_3um").isNotNull() &
        (F.coalesce(F.col("ultimo_sow"), F.lit(0)) < F.col("prom_3um")) &
        ((F.coalesce(F.col("ultimo_sow"), F.lit(0)) / F.col("prom_3um")) - 1).between(-0.5, -0.1)
    ).select("codclavepartycli")

# Crear resultados PDM para diferentes segmentos
resultados_pdm_bx_py = crear_resultados_pdm(
    ["X1N", "X1E", "Q1N", "Q1E"], 
    "VISA", 
    "02"
)

resultados_pdm_cons = crear_resultados_pdm(
    ["M1N", "M1E"], 
    "VISA"
)

resultados_pdm_enalta = crear_resultados_pdm(
    ["LEN", "LEE"], 
    "VISA"
)

# Crear bases PDM finales
base_pdm_bx_py = base_tc_campania.filter(
    (F.col("flgclipd") == "N") &
    (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
    (F.col("codmes") == cod_mes)
).join(
    resultados_pdm_bx_py,
    "codclavepartycli",
    "inner"
).join(
    base_beneficios_amex,
    "codclavepartycli",
    "left_anti"
).select("codclavepartycli").dropDuplicates()

base_pdm_cons = base_tc_campania.filter(
    (F.col("flgclipd") == "N") &
    (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
    (F.col("codmes") == cod_mes)
).join(
    resultados_pdm_cons,
    "codclavepartycli",
    "inner"
).select("codclavepartycli").dropDuplicates()

base_pdm_enalta = base_tc_campania.filter(
    (F.col("flgclipd") == "N") &
    (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
    (F.col("codmes") == cod_mes)
).join(
    resultados_pdm_enalta,
    "codclavepartycli",
    "inner"
).join(
    base_beneficios_amex,
    "codclavepartycli",
    "left_anti"
).select("codclavepartycli").dropDuplicates()

# ----- Bases de Bonometa -------
# Función para crear bases de bonometa
def crear_base_bonometa(subsegmentos, mto_min_default, mto_bono_factor, mto_bono_min, mto_trx_max, anti_join_dfs=None):
    base = base_tc_campania.filter(
        (F.col("flgclipd") == "N") &
        (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
        (F.col("destipmarcatarjeta") == "VISA") &
        (F.col("ctdmesaperturaprimeratarjetaactiva") > 3) &
        (F.col("codsubsegmento").isin(subsegmentos)) &
        (F.col("mtoprmtrxtarjetacreditosolu3m") <= F.col("mtolineacreditosol") * 0.75) &
        (F.col("mtoprmtrxtarjetacreditosolu3m") >= 0) &
        (F.col("mtoprmtrxtarjetacreditosolu3m") <= mto_trx_max) &
        (F.col("codmes") == cod_mes)
    )
    
    # Aplicar anti-joins si hay dataframes especificados
    if anti_join_dfs:
        for df in anti_join_dfs:
            base = base.join(df, "codclavepartycli", "left_anti")
    
    # Calcular montos de meta y bono
    return base.withColumn(
        "mtometa1consumosol",
        F.round(
            F.when(
                F.col("mtoprmtrxtarjetacreditosolu3m") * 1.2 <= mto_min_default,
                mto_min_default
            ).otherwise(
                F.col("mtoprmtrxtarjetacreditosolu3m") * 1.2
            ),
            0
        )
    ).withColumn(
        "mtobonometa1consumocumplidasol",
        F.round(
            F.when(
                mto_bono_factor * F.col("mtometa1consumosol") >= mto_bono_min,
                mto_bono_min
            ).otherwise(
                mto_bono_factor * F.col("mtometa1consumosol")
            ),
            1
        )
    ).select("codclavepartycli", "mtometa1consumosol", "mtobonometa1consumocumplidasol", "codsubsegmento")

# Crear bases de bonometa para diferentes segmentos
base_bonometa_cons_py = crear_base_bonometa(
    ["M1N", "M1E", "Q1N", "Q1E"],
    100,
    0.1,
    100,
    3500,
    [base_pdm_bx_py, base_pdm_cons]
)

base_bonometa_bx_nl = crear_base_bonometa(
    ["X1N", "X1E", "LEN", "LEE"],
    150,
    0.15,
    150,
    4500,
    [base_beneficios_amex, base_pdm_bx_py, base_pdm_enalta]
)

# ----- GENERACIÓN CAMPAÑA -----

# Función para crear un dataframe de campaña base
def crear_df_campania_base(base_cliente, codigo_campania, filtro_df, join_meta_df=None):
    # Obtener configuración de la campaña
    producto_campania = spark.read.table("catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.md_desproductocampaniavdi") \
        .filter(F.col("codcampaniavdi") == codigo_campania)
    
    # Filtrar clientes base
    df_base = base_cliente.filter(
        (F.col("flgmarcausoprincipaltarjetacredito") == "S") &
        (F.col("codmes") == 202507) &
        (F.col("flgclipd") == "N")
    ).join(
        filtro_df.select("codclavepartycli"),
        "codclavepartycli",
        "inner"
    ).join(
        producto_campania,
        F.lit(True),
        "cross"
    )
    
    # Crear ventana para ROW_NUMBER
    window_spec = Window.orderBy(F.rand())
    
    # Seleccionar y preparar campos
    result_df = df_base.select(
        F.col("codclavepartycli"),
        F.col("tiprolcli"),
        F.col("codproductovdi"),
        F.col("codcampaniavdi"),
        F.lit(None).cast("string").alias("fecdia"),
        F.col("codinternocomputacional"),
        F.col("codclaveunicocli"),
        (F.col("codmes") + 1).alias("codmes"),
        F.col("desproductovdi"),
        F.col("descampaniavdi")
    )
   
    # Si hay dataframe de metas, hacer join
    if join_meta_df is not None:
        result_df = result_df.join(
            join_meta_df.select("codclavepartycli", "mtometa1consumosol", "mtobonometa1consumocumplidasol"),
            "codclavepartycli",
            "left"
        )
    else:
        result_df = result_df.select(
            "*",
            F.lit(None).cast("double").alias("mtometa1consumosol"),
            F.lit(None).cast("double").alias("mtobonometa1consumocumplidasol")
        )
    
    # Agregar campos adicionales
    result_df = result_df.select(
        "*",
        F.lit(None).cast("double").alias("mtometa2consumosol"),
        F.lit(None).cast("double").alias("mtometa3consumosol"),
        F.lit(None).cast("double").alias("mtobonometa2consumocumplidasol"),
        F.lit(None).cast("double").alias("mtobonometa3consumocumplidasol"),
        F.row_number().over(window_spec).alias("descomentariocampania"),
        F.lit(None).cast("string").alias("codpilotocontrolvdi"),
        F.lit(None).cast("string").alias("despilotocontrolvdi"),
        F.lit(None).cast("string").alias("desglosafinalidadpilotocontrol"),
        F.lit(None).cast("string").alias("flgclienviocomunicacion"),
        F.lit(None).cast("string").alias("fecrutina"),
        F.lit(None).cast("string").alias("fecactualizacionregistro"),
        F.lit(None).cast("string").alias("tipfrecuenciaregistro")
    )
    
    return result_df

# Crear los dataframes para cada campaña
df_campania_qore = crear_df_campania_base(
    base_tc_campania_ext, 
    "TCC0042", 
    transversal_qore
)

df_campania_amex = crear_df_campania_base(
    base_tc_campania, 
    "TCC0055", 
    base_beneficios_amex
)

df_campania_pdm_bx_py = crear_df_campania_base(
    base_tc_campania_ext, 
    "TCC0079", 
    base_pdm_bx_py
)

df_campania_pdm_cons = crear_df_campania_base(
    base_tc_campania_ext, 
    "TCC0101", 
    base_pdm_cons
)

df_campania_pdm_enalta = crear_df_campania_base(
    base_tc_campania_ext, 
    "TCC0033", 
    base_pdm_enalta
)

df_campania_bonometa_cons_py = crear_df_campania_base(
    base_tc_campania_ext, 
    "TCC0038", 
    base_bonometa_cons_py, 
    base_bonometa_cons_py
)

df_campania_bonometa_bx_nl = crear_df_campania_base(
    base_tc_campania_ext, 
    "TCC0039", 
    base_bonometa_bx_nl, 
    base_bonometa_bx_nl
)

# Unir todos los dataframes de campaña
df_campania_final = df_campania_qore.unionAll(
    df_campania_amex
).unionAll(
    df_campania_pdm_bx_py
).unionAll(
    df_campania_pdm_cons
).unionAll(
    df_campania_pdm_enalta
).unionAll(
    df_campania_bonometa_cons_py
).unionAll(
    df_campania_bonometa_bx_nl
)

# Insertar en la tabla destino
df_campania_final.write \
    .mode("append") \
    .insertInto("catalog_lhcl_prod_bcp.bcp_edv_growdigtc_001.hd_clientetarjetacreditocampaniaconsumovdi")
