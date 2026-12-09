#!/usr/bin/env python3
"""Coste de una impresión 3D (Bambu Lab P1S + AMS).

Uso:
  coste.py --proyecto Soporte --pieza Brazo --material PLA --gramos 45 --horas 2.5 \
           [--tipo Prototipo|Final] [--para Yo|Cliente] [--margen 30] [--unidades 1] \
           [--xlsx ruta.xlsx]

Imprime un resumen, la fila para Google Sheets (celdas separadas por |||)
y, con --xlsx, añade la fila al Excel (lo crea si no existe).
"""
import argparse
import datetime as dt
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
COLUMNAS = ["Fecha", "Proyecto", "Pieza", "Tipo", "Para", "Material", "Unidades",
            "Gramos", "Horas", "Filamento €", "Luz €", "Máquina €", "Merma €",
            "Coste total €", "Margen %", "Precio venta €"]


def cargar_config():
    with open(os.path.join(AQUI, "..", "config.json"), encoding="utf-8") as f:
        return json.load(f)


def calcular(cfg, filamentos, horas, margen):
    """filamentos: lista de (material, gramos)."""
    mats = cfg["materiales"]
    filamento = sum(g / 1000 * mats[m]["eur_kg"] for m, g in filamentos)
    principal = max(filamentos, key=lambda x: x[1])[0]  # el de más gramos marca el consumo
    luz = mats[principal]["vatios"] / 1000 * horas * cfg["eur_kwh"]
    maquina = horas * (cfg["precio_maquina"] / cfg["vida_horas"] + cfg["mantenimiento_eur_h"])
    merma = (filamento + luz) * cfg["merma_pct"] / 100
    total = filamento + luz + maquina + merma
    precio = total * (1 + margen / 100)
    return {"filamento": filamento, "luz": luz, "maquina": maquina,
            "merma": merma, "total": total, "precio": precio}


def num(x):
    return f"{x:.2f}".replace(".", ",")  # Sheets/Excel en español


def main():
    cfg = cargar_config()
    p = argparse.ArgumentParser()
    p.add_argument("--proyecto", required=True)
    p.add_argument("--pieza", required=True)
    p.add_argument("--material", choices=list(cfg["materiales"]))
    p.add_argument("--gramos", type=float, help="Total de Bambu Studio (incluye purga AMS)")
    p.add_argument("--filamento", action="append", default=[],
                   help="MATERIAL:GRAMOS, repetible (p. ej. PLA:30 --filamento PETG:12,5)")
    p.add_argument("--horas", type=float, required=True)
    p.add_argument("--tipo", default="Final", choices=["Prototipo", "Final"])
    p.add_argument("--para", default="Yo", choices=["Yo", "Cliente"])
    p.add_argument("--margen", type=float, default=None)
    p.add_argument("--unidades", type=int, default=1)
    p.add_argument("--xlsx")
    a = p.parse_args()

    filamentos = []
    for f in a.filamento:
        m, g = f.split(":")
        m = m.strip().upper()
        if m not in cfg["materiales"]:
            p.error(f"material desconocido: {m}")
        filamentos.append((m, float(g.replace(",", "."))))
    if a.material and a.gramos is not None:
        filamentos.append((a.material, a.gramos))
    if not filamentos:
        p.error("indica --filamento MAT:G o --material y --gramos")
    gramos = sum(g for _, g in filamentos)
    material = "+".join(f"{m} {num(g)}g" for m, g in filamentos) if len(filamentos) > 1 else filamentos[0][0]

    margen = a.margen if a.margen is not None else (cfg["margen_cliente_pct"] if a.para == "Cliente" else 0)
    c = calcular(cfg, filamentos, a.horas, margen)
    fila = [dt.date.today().strftime("%d/%m/%Y"), a.proyecto, a.pieza, a.tipo, a.para,
            material, str(a.unidades), num(gramos), num(a.horas),
            num(c["filamento"]), num(c["luz"]), num(c["maquina"]), num(c["merma"]),
            num(c["total"]), num(margen), num(c["precio"])]

    print(f"Filamento {num(c['filamento'])} € | Luz {num(c['luz'])} € | Máquina {num(c['maquina'])} € | "
          f"Merma {num(c['merma'])} €")
    print(f"COSTE TOTAL: {num(c['total'])} €  ({num(c['total'] / a.unidades)} €/ud)")
    if margen:
        print(f"PRECIO VENTA (+{num(margen)} %): {num(c['precio'])} €  ({num(c['precio'] / a.unidades)} €/ud)")
    print("FILA_SHEETS=" + "|||".join(fila))

    if a.xlsx:
        from openpyxl import Workbook, load_workbook
        if os.path.exists(a.xlsx):
            wb = load_workbook(a.xlsx)
            ws = wb.active
        else:
            wb = Workbook()
            ws = wb.active
            ws.title = "Registro"
            ws.append(COLUMNAS)
        vals = [dt.date.today(), a.proyecto, a.pieza, a.tipo, a.para, material, a.unidades,
                gramos, a.horas] + [round(c[k], 2) for k in
                ("filamento", "luz", "maquina", "merma", "total")] + [margen, round(c["precio"], 2)]
        ws.append(vals)
        ws.cell(ws.max_row, 1).number_format = "DD/MM/YYYY"
        wb.save(a.xlsx)
        print(f"Añadido a {a.xlsx}")


if __name__ == "__main__":
    sys.exit(main())
