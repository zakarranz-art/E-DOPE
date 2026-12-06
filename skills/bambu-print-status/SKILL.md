---
name: bambu-print-status
description: Consulta el estado de una impresora Bambu Lab (tiempo restante, porcentaje, capa, estado, nombre del trabajo). Úsala cuando el usuario pregunte, por voz o texto, cosas como "¿cuánto le queda a la impresión?", "¿cómo va la Bambu?", "¿ha terminado la impresora?" o "estado de la impresora 3D".
---

# Estado de impresión Bambu Lab

Ejecuta en el PC del usuario:

```bash
python3 scripts/bambu_status.py
```

El script lee la configuración de `~/.bambu_status.json` (o variables de entorno) y devuelve JSON con:
`estado`, `trabajo`, `progreso_pct`, `minutos_restantes`, `fin_estimado`, `capa`, `capas_total`.

## Cómo responder
- Respuesta **corta y hablada** (se usa desde el chat de voz del móvil). Ej.:
  "Quedan 1 h 25 min (62 %). Terminará sobre las 18:40."
- `estado` = `FINISH` → "La impresión ha terminado." · `IDLE` → "No hay ninguna impresión en curso." · `PAUSE` → avisa de que está pausada · `FAILED` → avisa del fallo.
- Si el script falla por falta de config, ejecuta `python3 scripts/bambu_status.py --setup` y guía al usuario.
- Si falta la librería: `pip install paho-mqtt`.

## Configuración (`~/.bambu_status.json`)
Modo **cloud** (funciona fuera de casa):
```json
{"mode": "cloud", "region": "eu", "serial": "01P00A...", "email": "...", "password": "..."}
```
(Tras el primer login se guardan `token` y `uid`; si Bambu pide código por email, `--setup` lo solicita.)

Modo **lan** (misma red, más fiable):
```json
{"mode": "lan", "ip": "192.168.1.50", "serial": "01P00A...", "access_code": "12345678"}
```
IP y código de acceso: pantalla de la impresora → Ajustes → Red / WLAN.
