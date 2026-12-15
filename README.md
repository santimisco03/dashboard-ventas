# Dashboard de Ventas · Python + SQL

Análisis de ventas de una tienda de celulares: carga los datos en una base **SQLite**, los analiza con **consultas SQL** y genera un **reporte web** con KPIs, gráficos y conclusiones.

**Ver el dashboard:** https://santimisco03.github.io/dashboard-ventas/

> Los datos son **ficticios**: los genera `generar_datos.py` con una semilla fija, inspirados en mi experiencia vendiendo iPhones de forma independiente. No contienen información real de clientes.

## Qué muestra

- **KPIs:** facturación, ganancia, margen, cantidad de ventas, ticket promedio y porcentaje de recompra.
- **Evolución mensual** de facturación y ganancia.
- **Rendimiento por producto** (unidades, facturación y margen).
- **Ventas por canal** (Instagram, WhatsApp, Marketplace, recomendación) y por **día de la semana**.
- **Ventas por provincia** y **top 10 de clientes que recompraron**.
- **Conclusiones automáticas** para tomar decisiones comerciales (mejor mes, canal más rentable, etc.).

## Tecnologías

- **Python 3** (solo biblioteca estándar: `sqlite3`, `csv`, `json`)
- **SQL** (SQLite): `GROUP BY`, `HAVING`, agregaciones, `CASE`, funciones de fecha
- **HTML/CSS** + **Chart.js** para los gráficos

## Estructura

```
dashboard-ventas/
├── generar_datos.py   # crea data/ventas.csv con ventas ficticias
├── consultas.sql      # todas las consultas del análisis
├── dashboard.py       # carga el CSV en SQLite, ejecuta las consultas y genera index.html
├── data/ventas.csv    # dataset de ejemplo
└── index.html         # reporte generado
```

## Cómo correrlo

```bash
python generar_datos.py   # opcional: regenera los datos
python dashboard.py       # genera index.html
```

Después abrí `index.html` en el navegador. No hace falta instalar ninguna librería.

## Ejemplo de consulta

```sql
SELECT canal,
       COUNT(*)                  AS ventas,
       SUM(precio_usd)           AS facturacion,
       ROUND(AVG(precio_usd), 0) AS ticket_promedio
FROM ventas
GROUP BY canal
ORDER BY ventas DESC;
```

---

Hecho por **Santiago Miscovich** · Estudiante de Ingeniería en Sistemas de Información (UTN FRSR)
