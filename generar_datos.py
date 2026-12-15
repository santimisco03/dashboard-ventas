"""Genera un set de ventas FICTICIO de una tienda de celulares para el dashboard.

Los datos son inventados (semilla fija) para que el proyecto se pueda correr
y mostrar sin exponer información real de clientes.

Uso:
    python generar_datos.py            # crea data/ventas.csv
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEMILLA = 2026
INICIO = date(2025, 1, 1)
FIN = date(2026, 11, 30)

# modelo: (precio de venta USD, costo USD, peso de popularidad)
PRODUCTOS = {
    "iPhone 13": (420, 340, 0.18),
    "iPhone 14": (520, 430, 0.20),
    "iPhone 15": (680, 570, 0.22),
    "iPhone 15 Pro": (880, 750, 0.14),
    "iPhone 16": (820, 700, 0.16),
    "iPhone 16 Pro": (1080, 930, 0.10),
}
CANALES = {"Instagram": 0.40, "WhatsApp": 0.30, "Marketplace": 0.20, "Recomendación": 0.10}
PROVINCIAS = {"Mendoza": 0.55, "San Juan": 0.12, "Córdoba": 0.12, "Buenos Aires": 0.13, "San Luis": 0.08}


def elegir(pesos: dict) -> str:
    return random.choices(list(pesos), weights=list(pesos.values()), k=1)[0]


def main() -> None:
    random.seed(SEMILLA)
    salida = Path(__file__).parent / "data" / "ventas.csv"
    salida.parent.mkdir(exist_ok=True)

    filas = []
    clientes_previos = []
    id_venta = 1
    dia = INICIO
    while dia <= FIN:
        # más ventas en noviembre/diciembre y fines de semana
        base = 0.55 + (0.35 if dia.month in (11, 12) else 0) + (0.25 if dia.weekday() >= 4 else 0)
        # crecimiento suave a lo largo del tiempo
        base *= 1 + (dia - INICIO).days / 900
        cantidad = sum(random.random() < base / 2 for _ in range(2))
        for _ in range(cantidad):
            modelo = random.choices(list(PRODUCTOS), weights=[p[2] for p in PRODUCTOS.values()], k=1)[0]
            precio, costo, _ = PRODUCTOS[modelo]
            precio = round(precio * random.uniform(0.95, 1.06))
            costo = round(costo * random.uniform(0.97, 1.03))
            if clientes_previos and random.random() < 0.18:
                cliente = random.choice(clientes_previos)
                recompra = 1
            else:
                cliente = f"C{len(clientes_previos) + 1:04d}"
                clientes_previos.append(cliente)
                recompra = 0
            filas.append({
                "id_venta": id_venta,
                "fecha": dia.isoformat(),
                "cliente_id": cliente,
                "producto": modelo,
                "canal": elegir(CANALES),
                "provincia": elegir(PROVINCIAS),
                "precio_usd": precio,
                "costo_usd": costo,
                "recompra": recompra,
            })
            id_venta += 1
        dia += timedelta(days=1)

    with salida.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"Generadas {len(filas)} ventas ficticias en {salida}")


if __name__ == "__main__":
    main()
