-- Ejemplo de consulta SQL para pruebas del traductor
-- Esta consulta tiene complejidad intermedia con joins y agregaciones

SELECT DISTINCT
    cl.codinternocomputacional,
    tc.fecdia,
    tc.mtotrx,
    dm.desisomoneda,
    COUNT(*) as total_transacciones,
    SUM(tc.mtotrx) as monto_total
FROM catalog_lhcl_prod_bcp.bcp_udv_int_v.h_transaccion_cuenta tc
LEFT JOIN catalog_lhcl_prod_bcp.bcp_udv_int_v.m_cliente cl 
    ON tc.codclavepartycli = cl.codclavepartycli
LEFT JOIN catalog_lhcl_prod_bcp.bcp_udv_int_v.m_moneda dm 
    ON tc.codmoneda = dm.codmoneda
WHERE tc.fecdia >= '2024-01-01'
    AND tc.fecdia <= '2024-12-31'
    AND tc.mtotrx > 0
    AND cl.flgclibaja = 'N'
GROUP BY 
    cl.codinternocomputacional,
    tc.fecdia,
    tc.mtotrx,
    dm.desisomoneda
ORDER BY tc.fecdia DESC, monto_total DESC;