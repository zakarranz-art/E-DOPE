---
name: costes-impresion-3d
description: Calcula el coste de impresiones 3D (P1S, PLA/PETG) cuando el usuario pide cotizar o el coste de una pieza; toma gramos y horas de Bambu Studio y lo registra en Sheets o Excel.
---

# Costes de impresión 3D

Responde en español, lo más corto posible. No hagas presupuestos ni PDF: solo coste y registro en hoja de cálculo.

## 1. Datos
Si el usuario pide cotizar la impresora o la pieza sin dar datos, léelos tú en Bambu Studio (abajo) y **no preguntes nada**: proyecto y pieza = nombre de la pieza, tipo Final, para Yo, 1 unidad (salvo que el usuario diga otra cosa).
Si da los datos él, usa los suyos.

Cómo leer los datos en Bambu Studio (sin preguntar al usuario):

**Reglas de ventana (obligatorias):**
- NUNCA uses computer_open_application con Bambu Studio, ni aunque no lo veas en pantalla: casi siempre ya está abierto y eso abre una ventana nueva con un proyecto viejo.
- NUNCA abras proyectos, archivos ni "Proyectos recientes", ni uses Archivo > Abrir.
- Para encontrar la ventana: haz una captura; si no se ve, haz clic en el icono de Bambu Studio de la barra de tareas o usa Alt+Tab hasta verla. Si al pasar el ratón por el icono salen varias ventanas, elige la que muestre el proyecto con la pieza que se imprime.
- Si después de eso no encuentras ninguna ventana, NO la abras: di "No encuentro Bambu Studio abierto" y para.
- Comprueba que el nombre del proyecto o de la placa en Previsualización coincide con la pieza de Dispositivo. Si no coincide, no cotices: di "El proyecto abierto no es el que se imprime".

0. Pide acceso a Bambu Studio con computer_resolve_access y computer_request_access (no lo abras).
a. En la ventana ya abierta, pestaña "Dispositivo", anota el nombre de la pieza que se imprime.
b. Cambia a la pestaña **"Previsualización"** en esa misma ventana.
c. Arriba a la derecha, dentro de la vista de la pieza, está el panel **"Resultado del corte"** (resultado del laminado), ya desplegado. Lee:
   - El **tiempo total** de impresión.
   - Los gramos de **cada filamento** ("Filamento 1", "Filamento 2", …) y el total. Usa los gramos totales de cada uno (incluyen la purga).
d. En el lateral izquierdo, a media altura, está la lista de **filamentos del proyecto**: ahí ves qué material es cada número (Filamento 1 = el primero de la lista, etc.).
e. Traduce el nombre a material:
   - "PLA Basic" (Bambu Lab) → PLA
   - "Generic PETG" → PETG
   - Otro nombre con "PLA" → PLA; con "PETG" → PETG. Si es otro material, dilo y usa el precio del PLA como estimación.
f. Si el panel está plegado o tapado, despliégalo con un clic (sin cambiar nada más). No vuelvas a laminar ni toques ajustes.

## 2. Calcular
```bash
python3 <carpeta de esta skill>/scripts/coste.py \
  --proyecto "X" --pieza "Y" --filamento PLA:30,5 --filamento PETG:12 --horas 2.5 \
  [--tipo Prototipo] [--para Cliente] [--margen 25] [--unidades 1] [--xlsx ruta.xlsx]
```
En Windows usa `python` o `py` si `python3` no existe. Si no hay Python, calcula a mano con la fórmula de abajo.
Con un solo filamento vale también `--material PLA --gramos 45`. Horas en decimal (2 h 30 min = 2.5).

Fórmula (valores en `config.json`):
- Filamento = suma de (g/1000 × €/kg) de cada filamento
- Luz = W/1000 × h × €/kWh (PLA 110 W, PETG 140 W; se toma el del material con más gramos; 0,2874 €/kWh)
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
