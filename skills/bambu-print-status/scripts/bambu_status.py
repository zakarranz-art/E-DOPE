#!/usr/bin/env python3
"""Lee el estado de una impresora Bambu Lab por MQTT (cloud o LAN)."""
import getpass, json, os, ssl, sys, time, urllib.parse, urllib.request, datetime, subprocess, platform, glob

CFG = os.path.expanduser("~/.bambu_status.json")
ALLOWED = {"api.bambulab.com", "api.bambulab.cn"}
API = {"eu": "https://api.bambulab.com", "us": "https://api.bambulab.com", "cn": "https://api.bambulab.cn"}
BROKER = {"eu": "us.mqtt.bambulab.com", "us": "us.mqtt.bambulab.com", "cn": "cn.mqtt.bambulab.com"}


def load():
    c = json.load(open(CFG)) if os.path.exists(CFG) else {}
    for k in ("mode", "region", "serial", "email", "ip", "access_code", "token", "uid"):
        v = os.environ.get("BAMBU_" + k.upper())
        if v:
            c[k] = v
    c.setdefault("mode", "cloud"); c.setdefault("region", "eu")
    return c


def save(c):
    c = {k: v for k, v in c.items() if k != "password"}  # nunca guardar la contraseña
    with open(CFG, "w") as f:
        json.dump(c, f, indent=2)
    os.chmod(CFG, 0o600)


def _check(url):
    if urllib.parse.urlparse(url).hostname not in ALLOWED:
        sys.exit("Destino no permitido: %s" % url)


def post(url, data, token=None):
    _check(url)
    req = urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    return json.load(urllib.request.urlopen(req, timeout=15))


def get(url, token):
    _check(url)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
    return json.load(urllib.request.urlopen(req, timeout=15))


def login(c, password=None, code=None):
    base = API[c["region"]]
    if code:
        r = post(base + "/v1/user-service/user/login", {"account": c["email"], "code": code})
    else:
        r = post(base + "/v1/user-service/user/login", {"account": c["email"], "password": password})
        if not r.get("accessToken"):
            if r.get("loginType") == "verifyCode":
                post(base + "/v1/user-service/user/sendemail/code", {"email": c["email"], "type": "codeLogin"})
                if not sys.stdin.isatty():
                    sys.exit("Bambu pide código por email: ejecuta 'bambu_status.py --setup' en el PC.")
                return login(c, code=input("Código recibido por email: ").strip())
            sys.exit("Login fallido: %s" % r)
    c["token"] = r["accessToken"]
    c["uid"] = str(get(base + "/v1/design-user-service/my/preference", c["token"])["uid"])
    save(c)


def fetch(c):
    import paho.mqtt.client as mqtt
    serial = c["serial"]
    if c["mode"] == "lan":
        host, user, pwd = c["ip"], "bblp", c["access_code"]
    else:
        if not c.get("token"):
            sys.exit("Sesión de Bambu caducada o no configurada: ejecuta 'bambu_status.py --setup' en el PC.")
        host, user, pwd = BROKER[c["region"]], "u_" + c["uid"], c["token"]
    data, err = {}, []
    try:
        cl = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        cl = mqtt.Client()
    cl.username_pw_set(user, pwd)
    ctx = ssl.create_default_context()
    if c["mode"] == "lan":
        ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    cl.tls_set_context(ctx)

    def on_connect(cl, u, f, rc, *a):
        if rc != 0:
            err.append(str(rc)); return
        cl.subscribe("device/%s/report" % serial)
        cl.publish("device/%s/request" % serial,
                   json.dumps({"pushing": {"sequence_id": "0", "command": "pushall"}}))

    def on_message(cl, u, m):
        p = json.loads(m.payload).get("print", {})
        data.update(p)
        if "mc_remaining_time" in data and "gcode_state" in data:
            cl.disconnect()

    cl.on_connect, cl.on_message = on_connect, on_message
    cl.connect(host, 8883, 30)
    t = time.time()
    while time.time() - t < 20 and not err and not ("gcode_state" in data and "mc_remaining_time" in data):
        cl.loop(0.5)
    if err:
        if c["mode"] == "cloud":
            c.pop("token", None); save(c)
            sys.exit("Sesión de Bambu caducada: ejecuta 'bambu_status.py --setup' en el PC.")
        sys.exit("Conexión rechazada (%s). Revisa IP y código de acceso." % err[0])
    if not data:
        sys.exit("Sin respuesta de la impresora (¿apagada o sin conexión?).")
    return data


def _run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=15,
                           creationflags=0x08000000 if platform.system() == "Windows" else 0)
        return r.stdout.decode("utf-8", "ignore") + r.stdout.decode("cp850", "ignore")
    except Exception:
        return ""


def studio_running():
    if platform.system() == "Windows":
        # Lista completa de procesos (incluye ventanas minimizadas o en segundo plano)
        if "bambu" in _run(["tasklist", "/FO", "CSV", "/NH"]).lower():
            return True
        ps = _run(["powershell", "-NoProfile", "-Command",
                   "Get-Process | Where-Object { $_.ProcessName -like '*bambu*' } | Select -Expand ProcessName"])
        return bool(ps.strip())
    return bool(_run(["pgrep", "-if", "bambu.?studio"]).strip())


def studio_open(c):
    so = platform.system()
    path = c.get("studio_path")
    try:
        if so == "Windows":
            cands = [path] if path else []
            for base in (os.environ.get("ProgramFiles", r"C:\Program Files"),
                         os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                         os.environ.get("LOCALAPPDATA", "")):
                for exe_name in ("bambu-studio.exe", "BambuStudio.exe"):
                    cands += glob.glob(os.path.join(base, "Bambu*Studio*", exe_name))
            exe = next((x for x in cands if x and os.path.exists(x)), None)
            if not exe:
                return "no_encontrado"
            subprocess.Popen([exe], creationflags=0x00000008 | 0x00000200, close_fds=True)
        elif so == "Darwin":
            subprocess.Popen(["open", path or "-a", *([] if path else ["Bambu Studio"])])
        else:
            subprocess.Popen([path or "bambu-studio"], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "abierto_ahora"
    except Exception:
        return "no_encontrado"


def main():
    c = load()
    if "password" in c:  # limpiar contraseñas guardadas por versiones antiguas
        save(c); c.pop("password")
    studio = "ya_abierto" if studio_running() else studio_open(c)
    if "--check" in sys.argv:
        print(json.dumps({"bambu_studio_abierto": studio_running()})); return
    if "--setup" in sys.argv:
        c["mode"] = input("Modo [cloud/lan] (%s): " % c["mode"]).strip() or c["mode"]
        c["serial"] = input("Nº de serie: ").strip() or c.get("serial")
        if c["mode"] == "lan":
            c["ip"] = input("IP: ").strip(); c["access_code"] = input("Código de acceso: ").strip()
        else:
            c["region"] = input("Región [eu/us/cn] (%s): " % c["region"]).strip() or c["region"]
            c["email"] = input("Email Bambu: ").strip()
            c.pop("token", None); login(c, password=getpass.getpass("Contraseña (no se guarda): "))
        save(c); print("Configuración guardada en", CFG)
    if not c.get("serial"):
        sys.exit("Falta configuración: ejecuta 'bambu_status.py --setup'.")
    d = fetch(c)
    mins = int(d.get("mc_remaining_time") or 0)
    fin = (datetime.datetime.now() + datetime.timedelta(minutes=mins)).strftime("%H:%M") if mins else None
    print(json.dumps({
        "bambu_studio": studio,
        "estado": d.get("gcode_state"),
        "trabajo": d.get("subtask_name"),
        "progreso_pct": d.get("mc_percent"),
        "minutos_restantes": mins,
        "fin_estimado": fin,
        "capa": d.get("layer_num"),
        "capas_total": d.get("total_layer_num"),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
