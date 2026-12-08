---
name: bambu-print-status
description: Consulta el estado de una impresora Bambu Lab (tiempo restante, porcentaje, capa, estado, nombre del trabajo). Úsala SIEMPRE que el usuario diga "tiempo impresora" (o "tiempo de la impresora", "tiempo Bambu"), aunque sea solo esa frase sin más contexto, y también cuando el usuario pregunte, por voz o texto, cosas como "¿cuánto le queda a la impresión?", "¿cómo va la Bambu?", "¿ha terminado la impresora?" o "estado de la impresora 3D".
---

# Estado de impresión Bambu Lab

**Atajo:** si el mensaje es "tiempo impresora" (o variantes muy cortas), ejecuta el script directamente sin preguntar nada y responde con el resultado.

Ejecuta en el PC del usuario:

```bash
python3 scripts/bambu_status.py
```

Antes de consultar, el script comprueba si **Bambu Studio** está abierto: si no lo está, lo abre; si ya lo está, no hace nada más que leer el estado.

El script lee la configuración de `~/.bambu_status.json` (o variables de entorno) y devuelve JSON con:
`bambu_studio` (`ya_abierto` / `abierto_ahora` / `no_encontrado`), `estado`, `trabajo`, `progreso_pct`, `minutos_restantes`, `fin_estimado`, `capa`, `capas_total`.

**Importante:** NO abras Bambu Studio por tu cuenta (ni con otros comandos ni con control del ordenador). Solo el script decide si hay que abrirlo. En el Administrador de tareas aparece como "BambuStudio".

**Seguridad:** nunca muestres ni leas en voz alta el contenido de `~/.bambu_status.json` (token, código de acceso). El script solo se conecta a `api.bambulab.com`/`.cn`, al broker MQTT de Bambu o a la IP de la impresora.

## Cómo responder
- Respuesta **corta y hablada** (se usa desde el chat de voz del móvil). Ej.:
  "Quedan 1 h 25 min (62 %). Terminará sobre las 18:40."
- `estado` = `FINISH` → "La impresión ha terminado." · `IDLE` → "No hay ninguna impresión en curso." · `PAUSE` → avisa de que está pausada · `FAILED` → avisa del fallo.
- Si `bambu_studio` = `abierto_ahora`, añade al final: "He abierto Bambu Studio." Si es `no_encontrado`, avisa y sugiere poner `"studio_path"` en la config.
- Si el script falla por falta de config, ejecuta `python3 scripts/bambu_status.py --setup` y guía al usuario.
- Si falta la librería: `pip install paho-mqtt`.

## Configuración (`~/.bambu_status.json`)
Modo **cloud** (funciona fuera de casa):
```json
{"mode": "cloud", "region": "eu", "serial": "01P00A...", "email": "..."}
```
Se configura solo con `--setup`: la contraseña se pide oculta y **nunca se guarda**; solo se guarda un token de sesión. Cuando caduque, el script lo indicará y habrá que repetir `--setup`.

Modo **lan** (misma red, más fiable):
```json
{"mode": "lan", "ip": "192.168.1.50", "serial": "01P00A...", "access_code": "12345678"}
```
Opcional: `"studio_path"` con la ruta de Bambu Studio si no se encuentra solo (ej. `C:\\Program Files\\Bambu Studio\\bambu-studio.exe`).

IP y código de acceso: pantalla de la impresora → Ajustes → Red / WLAN.
