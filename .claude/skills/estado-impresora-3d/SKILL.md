---
name: "estado-impresora-3d"
description: "Cuando el usuario escriba \"3D\", \"impresora\" o \"tiempo impresora\", comprueba en Bambu Studio el estado y el tiempo restante de la impresión 3D. Si pide cotizar, también el coste."
---

# Estado de la impresora 3D

Se activa con mensajes como "3D", "impresora" o "tiempo impresora". No hagas preguntas: ejecuta los pasos y responde.

## Pasos

1. Pide acceso a Bambu Studio con computer_resolve_access y computer_request_access (el acceso caduca tras 2 h sin uso).
2. Usa la ventana de Bambu Studio que ya está abierta (tiene cargada la pieza que se imprime).

**Reglas de ventana (obligatorias):**
- NUNCA uses computer_open_application con Bambu Studio, ni aunque no lo veas en pantalla: casi siempre ya está abierto y eso abre una ventana nueva con un proyecto viejo.
- NUNCA abras proyectos, archivos ni "Proyectos recientes", ni uses Archivo > Abrir.
- Para encontrar la ventana: haz una captura; si no se ve, haz clic en el icono de Bambu Studio de la barra de tareas o usa Alt+Tab hasta verla. Si al pasar el ratón por el icono salen varias ventanas, elige la que muestre el proyecto con la pieza que se imprime.
- Si después de eso no encuentras ninguna ventana, NO la abras: di "No encuentro Bambu Studio abierto" y para.
- Comprueba que el nombre del proyecto o de la placa en Previsualización coincide con la pieza de Dispositivo. Si no coincide, no cotices: di "El proyecto abierto no es el que se imprime".

3. Abre la pestaña "Dispositivo" (arriba, junto a Preparar y Previsualización).
4. Si aparece un error de conexión, dilo tal cual. Si pasó la hora estimada de fin, indica que probablemente terminó.
5. Lee la sección "Progreso de la impresión": nombre de la pieza, porcentaje, capa actual/total, minutos restantes y hora estimada de fin.

**Solo si el usuario pide cotizar** ("cotiza", "cotización", "coste", "cuánto cuesta"); si no, para en el paso 5:

6. Datos para el coste. Cómo leer los datos en Bambu Studio (sin preguntar al usuario):
   a. Usa la ventana de Bambu Studio ya abierta (nunca abras otra). En la pestaña "Dispositivo" anota el nombre de la pieza.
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
7. Calcula el coste con la skill **costes-impresion-3d** (para = Yo, tipo = Final, salvo que el usuario diga otra cosa). Si esa skill no está, usa:
   - Filamento = suma de gramos de cada filamento/1000 × 20 €/kg
   - Luz = (PLA 110 W, PETG 140 W)/1000 × h × 0,2874 €/kWh
   - Máquina = h × 0,15 €/h
   - Merma = 5 % de (filamento + luz)
   - Precio cliente = coste × 1,30
8. Si Google Sheets está conectado en IFTTT, registra la fila como indica costes-impresion-3d. Si no, no lo menciones salvo que lo pidan.

## Respuesta

Muy corta, en español. Ejemplo:
"V4 tapa va al 42 %, quedan unos 48 min (termina a las 23:06)."
Si pidió cotizar, añade: "Coste: 1,40 € (45 g PLA, 2,5 h) · a cliente +30 %: 1,82 €."
Si está terminada: "Terminada, la impresora está libre."
Si una ventana tapa el dato, di que es una estimación.

No pulses pausa, stop ni ningún control de la impresora. Solo lectura. No lamines ni cambies nada en Bambu Studio.
