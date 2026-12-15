"""Dashboard de ventas con Python + SQL (SQLite).

1. Carga data/ventas.csv en una base SQLite (data/ventas.db).
2. Ejecuta las consultas de consultas.sql.
3. Genera index.html: un reporte con KPIs, gráficos (Chart.js) y tablas.

Solo usa la biblioteca estándar de Python (no hace falta instalar nada).

Uso:
    python generar_datos.py   # (opcional) regenera los datos ficticios
    python dashboard.py       # crea index.html
"""

import csv
import html
import json
import sqlite3
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
CSV = BASE / "data" / "ventas.csv"
DB = BASE / "data" / "ventas.db"
SQL = BASE / "consultas.sql"
SALIDA = BASE / "index.html"


def crear_base() -> sqlite3.Connection:
    """Crea la tabla ventas y la llena con el CSV."""
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute(
        """
        CREATE TABLE ventas (
            id_venta   INTEGER PRIMARY KEY,
            fecha      TEXT NOT NULL,
            cliente_id TEXT NOT NULL,
            producto   TEXT NOT NULL,
            canal      TEXT NOT NULL,
            provincia  TEXT NOT NULL,
            precio_usd INTEGER NOT NULL,
            costo_usd  INTEGER NOT NULL,
            recompra   INTEGER NOT NULL
        )
        """
    )
    with CSV.open(encoding="utf-8") as f:
        filas = [
            (int(r["id_venta"]), r["fecha"], r["cliente_id"], r["producto"], r["canal"],
             r["provincia"], int(r["precio_usd"]), int(r["costo_usd"]), int(r["recompra"]))
            for r in csv.DictReader(f)
        ]
    con.executemany("INSERT INTO ventas VALUES (?,?,?,?,?,?,?,?,?)", filas)
    con.execute("CREATE INDEX idx_fecha ON ventas(fecha)")
    con.commit()
    return con


def leer_consultas() -> dict:
    """Separa consultas.sql en bloques '-- name: clave'."""
    consultas, actual, lineas = {}, None, []
    for linea in SQL.read_text(encoding="utf-8").splitlines():
        if linea.startswith("-- name:"):
            if actual:
                consultas[actual] = "\n".join(lineas)
            actual, lineas = linea.split(":", 1)[1].strip(), []
        elif actual:
            lineas.append(linea)
    if actual:
        consultas[actual] = "\n".join(lineas)
    return consultas


def ejecutar(con, consultas: dict) -> dict:
    return {k: [dict(r) for r in con.execute(q).fetchall()] for k, q in consultas.items()}


def usd(n) -> str:
    return "US$ " + f"{round(n):,}".replace(",", ".")


def tabla(filas: list, columnas: list) -> str:
    cab = "".join(f"<th>{html.escape(t)}</th>" for _, t in columnas)
    cuerpo = ""
    for f in filas:
        celdas = ""
        for k, _ in columnas:
            v = f[k]
            if isinstance(v, (int, float)) and ("usd" in k or k == "facturacion"):
                v = usd(v)
            elif k.endswith("_pct"):
                v = f"{v}%"
            celdas += f"<td>{html.escape(str(v))}</td>"
        cuerpo += f"<tr>{celdas}</tr>"
    return f"<table><thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table>"


def generar_html(d: dict) -> str:
    k = d["kpis"][0]
    meses = d["por_mes"]
    mejor_mes = max(meses, key=lambda m: m["facturacion"])
    canal_top = d["por_canal"][0]
    prod_top = d["por_producto"][0]
    datos_js = json.dumps({
        "meses": [m["mes"] for m in meses],
        "facturacion": [m["facturacion"] for m in meses],
        "ganancia": [m["ganancia"] for m in meses],
        "productos": [p["producto"] for p in d["por_producto"]],
        "prod_fact": [p["facturacion"] for p in d["por_producto"]],
        "canales": [c["canal"] for c in d["por_canal"]],
        "canal_ventas": [c["ventas"] for c in d["por_canal"]],
        "dias": [x["dia"] for x in d["dia_semana"]],
        "dias_ventas": [x["ventas"] for x in d["dia_semana"]],
    }, ensure_ascii=False)

    kpis = [
        ("Facturación", usd(k["facturacion"])),
        ("Ganancia", usd(k["ganancia"])),
        ("Margen", f'{k["margen_pct"]}%'),
        ("Ventas", f'{k["ventas"]}'),
        ("Ticket promedio", usd(k["ticket_promedio"])),
        ("Clientes que recompran", f'{k["recompra_pct"]}%'),
    ]
    kpis_html = "".join(
        f'<div class="kpi"><span>{t}</span><strong>{v}</strong></div>' for t, v in kpis
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard de Ventas · Santiago Miscovich</title>
<script src="assets/chart.umd.min.js"></script>
<style>
  :root {{ --bg:#f6f7fb; --card:#fff; --ink:#1d2433; --muted:#6b7385; --line:#e3e6ee; --brand:#2f5bea; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--ink); }}
  header {{ background:var(--card); border-bottom:1px solid var(--line); padding:20px 28px; }}
  header h1 {{ margin:0; font-size:22px; }}
  header p {{ margin:4px 0 0; color:var(--muted); font-size:14px; }}
  .aviso {{ display:inline-block; margin-top:8px; font-size:12px; background:#fff6e0; color:#8a5a00; padding:3px 10px; border-radius:999px; }}
  main {{ max-width:1200px; margin:0 auto; padding:24px 28px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; }}
  .kpi {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }}
  .kpi span {{ display:block; color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.04em; }}
  .kpi strong {{ display:block; font-size:22px; margin-top:4px; }}
  .insights {{ background:var(--card); border:1px solid var(--line); border-left:4px solid var(--brand); border-radius:12px; padding:14px 18px; margin:18px 0; }}
  .insights h2 {{ font-size:15px; margin:0 0 6px; }}
  .insights li {{ margin:4px 0; font-size:14px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(420px,1fr)); gap:16px; }}
  .chart {{ position:relative; height:280px; }}
  .chart.tall {{ height:320px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px; }}
  .card.wide {{ grid-column:1/-1; }}
  .card h2 {{ font-size:15px; margin:0 0 12px; }}
  
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  th,td {{ padding:8px 10px; border-bottom:1px solid var(--line); text-align:left; }}
  th {{ color:var(--muted); font-size:12px; text-transform:uppercase; }}
  footer {{ text-align:center; color:var(--muted); font-size:12px; padding:24px; }}
  footer a {{ color:var(--brand); }}
</style>
</head>
<body>
<header>
  <h1>Dashboard de Ventas · Tienda de celulares</h1>
  <p>Período {meses[0]["mes"]} a {meses[-1]["mes"]} · Generado con Python + SQLite el {datetime.now():%d/%m/%Y}</p>
  <span class="aviso">Datos ficticios generados para demostración</span>
</header>
<main>
  <section class="kpis">{kpis_html}</section>

  <section class="insights">
    <h2>Conclusiones principales</h2>
    <ul>
      <li>El mejor mes fue <strong>{mejor_mes["mes"]}</strong>, con {usd(mejor_mes["facturacion"])} facturados.</li>
      <li><strong>{html.escape(canal_top["canal"])}</strong> es el canal que más vende ({canal_top["ventas"]} ventas): conviene priorizarlo en la prospección.</li>
      <li><strong>{html.escape(prod_top["producto"])}</strong> es el producto que más factura ({usd(prod_top["facturacion"])}).</li>
      <li>El {k["recompra_pct"]}% de las ventas son recompras: la postventa genera negocio.</li>
    </ul>
  </section>

  <section class="grid">
    <div class="card wide"><h2>Facturación y ganancia por mes (USD)</h2><div class="chart tall"><canvas id="cMes"></canvas></div></div>
    <div class="card"><h2>Facturación por producto</h2><div class="chart"><canvas id="cProd"></canvas></div></div>
    <div class="card"><h2>Ventas por canal</h2><div class="chart"><canvas id="cCanal"></canvas></div></div>
    <div class="card"><h2>Ventas por día de la semana</h2><div class="chart"><canvas id="cDia"></canvas></div></div>
    <div class="card"><h2>Ventas por provincia</h2>{tabla(d["por_provincia"], [("provincia","Provincia"),("ventas","Ventas"),("facturacion","Facturación")])}</div>
    <div class="card wide"><h2>Rendimiento por producto</h2>{tabla(d["por_producto"], [("producto","Producto"),("unidades","Unidades"),("facturacion","Facturación"),("margen_pct","Margen")])}</div>
    <div class="card wide"><h2>Top 10 clientes que recompraron</h2>{tabla(d["mejores_clientes"], [("cliente_id","Cliente"),("compras","Compras"),("total_usd","Total"),("ultima_compra","Última compra")])}</div>
  </section>
</main>
<footer>Proyecto de <a href="https://github.com/santimisco03" target="_blank" rel="noopener">Santiago Miscovich</a> · Python · SQL · Chart.js</footer>
<script>
const D = {datos_js};
const azul = "#2f5bea", verde = "#1f9d55";
const paleta = ["#2f5bea","#1f9d55","#c27c0e","#8e44ad","#d64545","#16a3b8"];
const usd = v => "US$ " + Math.round(v).toLocaleString("es-AR");
Chart.defaults.maintainAspectRatio = false;
new Chart(cMes, {{ type:"line", data:{{ labels:D.meses, datasets:[
  {{ label:"Facturación", data:D.facturacion, borderColor:azul, backgroundColor:azul+"22", fill:true, tension:.3 }},
  {{ label:"Ganancia", data:D.ganancia, borderColor:verde, backgroundColor:verde+"22", fill:true, tension:.3 }} ]}},
  options:{{ plugins:{{ tooltip:{{ callbacks:{{ label:c => c.dataset.label+": "+usd(c.raw) }} }} }}, scales:{{ y:{{ ticks:{{ callback:usd }} }} }} }} }});
new Chart(cProd, {{ type:"bar", data:{{ labels:D.productos, datasets:[{{ label:"Facturación", data:D.prod_fact, backgroundColor:azul }}] }},
  options:{{ indexAxis:"y", plugins:{{ legend:{{ display:false }} }}, scales:{{ x:{{ ticks:{{ callback:usd, maxRotation:0 }} }}, y:{{ ticks:{{ autoSkip:false }} }} }} }} }});
new Chart(cCanal, {{ type:"doughnut", data:{{ labels:D.canales, datasets:[{{ data:D.canal_ventas, backgroundColor:paleta }}] }}, options:{{ plugins:{{ legend:{{ position:"right" }} }} }} }});
new Chart(cDia, {{ type:"bar", data:{{ labels:D.dias, datasets:[{{ label:"Ventas", data:D.dias_ventas, backgroundColor:verde }}] }},
  options:{{ plugins:{{ legend:{{ display:false }} }} }} }});
</script>
</body>
</html>
"""


def main() -> None:
    if not CSV.exists():
        raise SystemExit("No existe data/ventas.csv. Corré primero: python generar_datos.py")
    con = crear_base()
    datos = ejecutar(con, leer_consultas())
    con.close()
    SALIDA.write_text(generar_html(datos), encoding="utf-8")
    k = datos["kpis"][0]
    print(f"Dashboard generado en {SALIDA.name}: {k['ventas']} ventas, facturación US$ {k['facturacion']:,}")


if __name__ == "__main__":
    main()
