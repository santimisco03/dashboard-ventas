-- Consultas que usa el dashboard. Cada bloque empieza con "-- name: <clave>".
-- Base: tabla ventas(id_venta, fecha, cliente_id, producto, canal, provincia,
--                    precio_usd, costo_usd, recompra)

-- name: kpis
SELECT
  COUNT(*)                                        AS ventas,
  SUM(precio_usd)                                 AS facturacion,
  SUM(precio_usd - costo_usd)                     AS ganancia,
  ROUND(AVG(precio_usd), 0)                       AS ticket_promedio,
  ROUND(100.0 * SUM(precio_usd - costo_usd) / SUM(precio_usd), 1) AS margen_pct,
  COUNT(DISTINCT cliente_id)                      AS clientes,
  ROUND(100.0 * SUM(recompra) / COUNT(*), 1)      AS recompra_pct
FROM ventas;

-- name: por_mes
SELECT
  substr(fecha, 1, 7)             AS mes,
  COUNT(*)                        AS ventas,
  SUM(precio_usd)                 AS facturacion,
  SUM(precio_usd - costo_usd)     AS ganancia
FROM ventas
GROUP BY mes
ORDER BY mes;

-- name: por_producto
SELECT
  producto,
  COUNT(*)                                             AS unidades,
  SUM(precio_usd)                                      AS facturacion,
  ROUND(100.0 * SUM(precio_usd - costo_usd) / SUM(precio_usd), 1) AS margen_pct
FROM ventas
GROUP BY producto
ORDER BY facturacion DESC;

-- name: por_canal
SELECT
  canal,
  COUNT(*)                        AS ventas,
  SUM(precio_usd)                 AS facturacion,
  ROUND(AVG(precio_usd), 0)       AS ticket_promedio
FROM ventas
GROUP BY canal
ORDER BY ventas DESC;

-- name: por_provincia
SELECT provincia, COUNT(*) AS ventas, SUM(precio_usd) AS facturacion
FROM ventas
GROUP BY provincia
ORDER BY ventas DESC;

-- name: mejores_clientes
SELECT
  cliente_id,
  COUNT(*)            AS compras,
  SUM(precio_usd)     AS total_usd,
  MAX(fecha)          AS ultima_compra
FROM ventas
GROUP BY cliente_id
HAVING compras > 1
ORDER BY total_usd DESC
LIMIT 10;

-- name: dia_semana
SELECT
  CASE strftime('%w', fecha)
    WHEN '0' THEN 'Dom' WHEN '1' THEN 'Lun' WHEN '2' THEN 'Mar'
    WHEN '3' THEN 'Mié' WHEN '4' THEN 'Jue' WHEN '5' THEN 'Vie' ELSE 'Sáb'
  END                AS dia,
  strftime('%w', fecha) AS orden,
  COUNT(*)           AS ventas
FROM ventas
GROUP BY orden
ORDER BY (CAST(orden AS INTEGER) + 6) % 7;
