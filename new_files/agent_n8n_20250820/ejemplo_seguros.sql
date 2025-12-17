-- Filtrado de datos de propensión de compra de seguros
WITH scorepropension_filtrado AS (
    SELECT 
        b.codclavepartycli,
        b.numscorepropensioncomprasegurosossalud,
        NTILE(10) OVER (ORDER BY b.numscorepropensioncomprasegurosossalud DESC) AS decil
    FROM catalog_lhcl_prod_bcp.bcp_ddv_seg_modvinteligente_vu.hm_scorepropensioncomprasegurosossalud b
    WHERE CODMES = (SELECT MAX(CODMES) FROM catalog_lhcl_prod_bcp.bcp_ddv_seg_modvinteligente_vu.hm_scorepropensioncomprasegurosossalud)
),

-- Filtrado de prospectos de clientes
prospecto_filtrado AS (
    SELECT 
        codclavepartycli,
        codinternocomputacional
    FROM catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.hm_prospectoclientesegurocampaniaextensionvdi
    WHERE CODMES = (SELECT MAX(CODMES) FROM catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.hm_prospectoclientesegurocampaniaextensionvdi)
        AND codsubsegmento IN ('X1N','M1N') 
        AND numedadcli >= 18 
        AND numedadcli < 60
        AND tippartyidentificacion = 1 -- SOLO DNI
),

-- Filtrado de suscripciones a mensajes instantáneos
suscripcion_filtrada AS (
    SELECT 
        codclavepartycli,
        fecactualizacionsuscripcionmensajeinstantaneo,
        dessistemaoperativo,
        fecdesactivacionsuscripcionmensajeinstantaneo
    FROM catalog_lhcl_prod_bcp.bcp_udv_int_vu.h_suscripcionmensajeinstantaneo
    WHERE fecdesactivacionsuscripcionmensajeinstantaneo IS NULL -- SI TIENEN DESACTIVADOS SUS NOTIFICACIONES
),

-- Filtrado de afiliados a banca móvil
afiliados_filtrados AS (
    SELECT  
        codclavepartycli
    FROM catalog_lhcl_prod_bcp.bcp_udv_int_vu.m_afiliadobancamovil
    WHERE flgdesafiliacion = 'N'
        AND flgregeliminadofuente = 'N'
    GROUP BY codclavepartycli
),

-- Clientes con alta propensión de compra
clientes_alta_propension AS (
    SELECT 
        p.codinternocomputacional,
        s.codclavepartycli
    FROM scorepropension_filtrado s
    INNER JOIN prospecto_filtrado p ON s.codclavepartycli = p.codclavepartycli
    WHERE s.decil IN (1)
    GROUP BY
        p.codinternocomputacional,
        s.codclavepartycli
),

-- Base 1: Clientes con datos completos
base_1 AS (
    SELECT 
        c.codinternocomputacional,
        m.codclavepartycli
    FROM clientes_alta_propension c
    INNER JOIN catalog_lhcl_prod_bcp.bcp_udv_int_vu.m_cliente m 
        ON c.codinternocomputacional = m.codinternocomputacional
    GROUP BY c.codinternocomputacional, m.codclavepartycli
),

-- Datos de dispositivos móviles
temporal_final AS (
    SELECT 
        a.codclavepartycli, 
        a.dessistemaoperativo AS mobile,
        a.fecactualizacionsuscripcionmensajeinstantaneo,
        ROW_NUMBER() OVER (PARTITION BY a.codclavepartycli ORDER BY a.fecactualizacionsuscripcionmensajeinstantaneo DESC) AS orden
    FROM suscripcion_filtrada a
    INNER JOIN afiliados_filtrados b ON a.codclavepartycli = b.codclavepartycli
    WHERE a.dessistemaoperativo = 'android'
),

-- Resultado final: Clientes de alta propensión con información de dispositivo móvil
tablon_final AS (
    SELECT 
    b1.codinternocomputacional,
    b1.codclavepartycli,
    tf.mobile
FROM base_1 b1
INNER JOIN (SELECT * FROM temporal_final WHERE orden = 1) tf 
    ON b1.codclavepartycli = tf.codclavepartycli
)

insert into catalog_lhcl_prod_bcp.bcp_edv_vtasdigitales_002.hm_clientecanalcontactabilidadcampaniasegurovdi(
codclavepartycli,
tiprolcli,
codproductovdi,
codcampaniavdi,
codmes,
codinternocomputacional,
codclaveunicocli,
desproductovdi,
descampaniavdi,
tipcanalcontactabilidadclivdi,
destipcanalcontactabilidadCLIvdi,
feciniciovigenciaseguro,
fecfinvigenciaseguro,
descomentariocampania,
codpilotocontrolvdi,
despilotocontrolvdi,
desglosafinalidadpilotocontrol,
flgclienviocomunicacion,
fecrutina,
fecactualizacionregistro,
tipfrecuenciaregistro,
fecdia
)
SELECT 
t1.codclavepartycli,
t1.tiprolcli,
T2.codproductovdi,
t2.codcampaniavdi,
t1.codmes+1,
T1.codinternocomputacional,
T1.codclaveunicocli,
t2.desproductovdi,
t2.descampaniavdi,
'MAIL' tipcanalcontactabilidadclivdi,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL,
  NULL
from 
catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vU.HM_PROSPECTOCLIENTESEGUROCAMPANIAEXTENSIONVDI  T1
LEFT JOIN catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.md_desproductocampaniavdi T2
ON T2.codcampaniavdi = 'SOS0002'
where flgclicontactablecorreoelectronico=1
-- AND flgafiliacionyape=1
AND ctdctaahorro>=1
AND flgleyproteccionusodatopersonal=1
AND T1.codmes = (SELECT MAX(CODMES) FROM catalog_lhcl_prod_bcp.bcp_ddv_vdi_campaniavdi_vu.hm_prospectoclientesegurocampaniaextensionvdi)
-- AND numedadcli BETWEEN 18 AND 50
and codclavepartycli in (select codclavepartycli from tablon_final group by codclavepartycli);

 