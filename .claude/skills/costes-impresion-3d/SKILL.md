---
name: costes-impresion-3d
description: Calcula el coste de impresiones 3D (P1S, PLA/PETG) cuando el usuario pide cotizar o el coste de una pieza; toma gramos y horas de Bambu Studio y lo registra en Sheets o Excel.
---

# Costes de impresión 3D

Responde en español, lo más corto posible. No hagas presupuestos ni PDF: solo coste y registro en hoja de cálculo.

## 1. Datos a pedir (solo los que falten)
- Proyecto y pieza.
- Material: PLA o PETG (Bambu Lab).
- Gramos y horas **de Bambu Studio** (pestaña de resumen tras laminar; usa el peso total, incluida la purga del AMS). Si el usuario dice "cotiza la pieza/la impresora" sin dar datos, léelos tú en la ventana de Bambu Studio que ya esté abierta (pestaña Previsualización), siguiendo los pasos 1, 2 y 6 de la skill estado-impresora-3d. No abras una ventana nueva de Bambu Studio si ya hay una abierta.
- Tipo: `Prototipo` o `Final` (por defecto Final).
- Para: `Yo` (sin margen, por defecto) o `Cliente` (margen del 30 % por defecto; el usuario puede pedir 25 %).
- Unidades (por defecto 1).

## 2. Calcular
```bash
python3 <carpeta de esta skill>/scripts/coste.py \
  --proyecto "X" --pieza "Y" --material PLA --gramos 45 --horas 2.5 \
  [--tipo Prototipo] [--para Cliente] [--margen 25] [--unidades 1] [--xlsx ruta.xlsx]
```
Fórmula (valores en `config.json`):
- Filamento = g/1000 × €/kg
- Luz = W/1000 × h × €/kWh (0,2874 €/kWh, de la factura de 39,08 € por 136 kWh)
- Máquina = h × (600 € / 5000 h + 0,03 €/h de mantenimiento)
- Merma = 5 % de (filamento + luz), por fallos
- Precio = coste × (1 + margen)

## 3. Registrar
**Google Sheets (preferido), vía IFTTT:** llama a `mcp__IFTTT__run_action` con
`service_slug: google_sheets`, `slug: append_to_google_spreadsheet`,
`filename: "Costes impresion 3D"`, `path: "Impresion 3D"` y `formatted_row` = la línea `FILA_SHEETS=` del script (sin ese prefijo).
- La primera vez, añade antes una fila de cabecera:
  `Fecha|||Proyecto|||Pieza|||Tipo|||Para|||Material|||Unidades|||Gramos|||Horas|||Filamento €|||Luz €|||Máquina €|||Merma €|||Coste total €|||Margen %|||Precio venta €`
- Si Google Sheets no está conectado en IFTTT, usa `mcp__IFTTT__connect_service` (`google_sheets`) y dale al usuario el enlace para autorizarlo.
- Cada fila gasta 15 créditos de IFTTT (el plan gratuito tiene 1000 al mes).

**Excel (alternativa):** pasa `--xlsx <ruta>`. El script crea el archivo si no existe.

## 4. Proyectos con prototipos
Los prototipos se pagan con la pieza final. Coste del proyecto = suma del `Coste total €` de todas sus filas (prototipos + final). Si es para un cliente: precio = coste del proyecto × (1 + margen) ÷ unidades. Si te lo piden, suma las filas del proyecto (pide el Excel o los datos) y da el total.

## 5. Respuesta
Una línea con el desglose y otra con el total (y el precio de venta si es para un cliente). Confirma dónde se ha registrado.

## Ajustes
Cambia los precios del filamento, el consumo o el margen en `config.json`. Si el usuario da un precio real por kg, actualízalo ahí.
