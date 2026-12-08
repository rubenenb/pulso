#!/usr/bin/env python3
"""
coros_a_pulso.py · Trae tus datos de COROS a Pulso, cada día y sin tocar nada.

Qué descarga:
  - Por día: VFC (HRV) nocturna y FC en reposo, de COROS Training Hub.
  - Tus actividades (carrera, natación, fuerza, bici…) con duración, distancia,
    FC media, kcal y carga de entrenamiento, para tener las sesiones al día sin
    apuntarlas a mano.
  El sueño no lo da la web de COROS, así que no se descarga.

Todo se guarda en la carpeta Pulso (por defecto, «Pulso» dentro de tu carpeta personal),
en coros-pulso.json. Cada ejecución añade los días nuevos sin borrar los anteriores.
En Pulso: Ajustes > Conexiones > Elegir carpeta, y la app lo importa sola al abrirse.
Si usas Pulso en el móvil con la sincronización de GitHub, configúralo con --github:
tras cada descarga sube los datos a tu repositorio privado y Pulso los recoge en
cualquier dispositivo.

No necesita instalar nada: solo Python 3.

Uso:
  python3 coros_a_pulso.py --instalar      Inicia sesión, descarga 60 días y lo programa
                                           cada día a las 7:40 y a las 21:40. Lo normal.
  python3 coros_a_pulso.py                 Descarga los últimos 60 días ahora.
  python3 coros_a_pulso.py 120             Descarga los últimos 120 días.
  python3 coros_a_pulso.py --diario        Lo que hace la tarea programada: últimos 5 días,
                                           sin preguntar nada.
  python3 coros_a_pulso.py --desinstalar   Quita la tarea programada.
  python3 coros_a_pulso.py --github        Conecta tu repositorio privado de GitHub (una vez).
  python3 coros_a_pulso.py --olvidar       Borra la sesión y el acceso guardados.
  Opciones: --carpeta RUTA (otra carpeta) · --horas 07:40,21:40 (otras horas al instalar)
            --region eu|en (servidor de COROS; por defecto lo detecta)

La primera vez pide el email y la contraseña de tu cuenta de COROS. Se guarda la sesión
en ~/.coros-pulso.json (solo legible por tu usuario). COROS cierra esa sesión si entras
en Training Hub desde el navegador; para que la tarea diaria pueda volver a entrar sola,
el script te pregunta si quieres recordar el acceso (email y la contraseña en forma de
hash MD5, que es como la envía la propia web de COROS). Si dices que no y la sesión
caduca, Pulso te avisa: vuelve a ejecutar el script a mano una vez.

En GitHub Actions (sin ordenador): define COROS_EMAIL y COROS_PASSWORD como secretos
y ejecuta  python3 coros_a_pulso.py --diario --carpeta entrada

Usa la API web no oficial de COROS Training Hub. Si COROS la cambia, puede dejar de ir.
"""
import argparse
import base64
import datetime as dt
import getpass
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SESION = Path.home() / ".coros-pulso.json"
CARPETA = Path.home() / "Pulso"
ARCHIVO = "coros-pulso.json"
LOG = "coros-pulso.log"
DIAS_GUARDADOS = 400
ETIQUETA = "com.pulso.coros"
CONFIG_GH = Path.home() / ".pulso-coros-github.json"
GH_API = os.environ.get("PULSO_GH_API", "https://api.github.com")
DIAS_SUBIDA = 21
SUBIBLES = re.compile(r"^(coros-pulso\.json|pulso-menu[^/]*\.json)$", re.I)
SERVIDORES = {"eu": "https://teameuapi.coros.com", "en": "https://teamapi.coros.com"}
if os.environ.get("PULSO_COROS_API"):  # para pruebas
    SERVIDORES = {"eu": os.environ["PULSO_COROS_API"], "en": os.environ["PULSO_COROS_API"]}
NAVEGADOR = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36"


# ---------------------------------------------------------------- utilidades
def limpia(d):
    return {k: v for k, v in d.items() if v is not None and v != ""}


def anota(carpeta, texto):
    """Añade una línea al registro (se guardan las últimas 300)."""
    ruta = carpeta / LOG
    linea = f"{dt.datetime.now().isoformat(timespec='seconds')}  {texto}"
    try:
        previas = ruta.read_text(encoding="utf-8").splitlines()[-299:] if ruta.exists() else []
        ruta.write_text("\n".join(previas + [linea]) + "\n", encoding="utf-8")
    except OSError:
        pass
    print(texto)


def guarda_privado(ruta, o):
    ruta.write_text(json.dumps(o, indent=1), encoding="utf-8")
    try:
        os.chmod(ruta, 0o600)
    except OSError:
        pass


def lee_json(ruta):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def fecha_de(v):
    s = str(v or "")
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if re.fullmatch(r"\d{8}", s) else None


# ---------------------------------------------------------------- COROS
class ErrorCoros(RuntimeError):
    def __init__(self, codigo, texto):
        super().__init__(texto)
        self.codigo = codigo


class Coros:
    def __init__(self, region, token=None, usuario=None):
        self.region, self.token, self.usuario = region, token, usuario

    def _pide(self, metodo, ruta, params=None, cuerpo=None):
        url = SERVIDORES[self.region] + ruta + ("?" + urllib.parse.urlencode(params) if params else "")
        cab = {"User-Agent": NAVEGADOR, "Accept": "application/json"}
        if cuerpo is not None:
            cab["Content-Type"] = "application/json"
        if self.token:
            cab["accessToken"] = self.token
            cab["yfheader"] = json.dumps({"userId": self.usuario})
        datos = json.dumps(cuerpo).encode() if cuerpo is not None else (b"" if metodo == "POST" else None)
        req = urllib.request.Request(url, data=datos, method=metodo, headers=cab)
        for intento in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    o = json.loads(r.read() or b"null")
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and intento < 2:
                    time.sleep(5 * (intento + 1))
                    continue
                if e.code in (401, 403):
                    raise ErrorCoros("1019", "la sesión de COROS no es válida")
                raise ErrorCoros(str(e.code), f"COROS respondió {e.code}")
            except ValueError:
                raise ErrorCoros("json", "COROS no ha devuelto datos válidos")
        if not isinstance(o, dict) or "result" not in o:
            raise ErrorCoros("json", "respuesta inesperada de COROS")
        if o.get("result") != "0000":
            raise ErrorCoros(str(o.get("result")), o.get("message") or f"COROS respondió {o.get('result')}")
        return o.get("data")

    def entra(self, email, pwd_md5):
        d = self._pide("POST", "/account/login", cuerpo={"account": email, "accountType": 2, "pwd": pwd_md5}) or {}
        if not d.get("accessToken"):
            raise ErrorCoros("login", "COROS no ha devuelto la sesión")
        self.token, self.usuario = d["accessToken"], d.get("userId")
        return self

    def dias(self, desde, hasta):
        """VFC nocturna y FC en reposo por día (analyse/dayDetail; hasta ~24 semanas por petición)."""
        out = {}
        ini = desde
        while ini <= hasta:
            fin = min(hasta, ini + dt.timedelta(days=160))
            d = self._pide("GET", "/analyse/dayDetail/query", {"startDay": ini.strftime("%Y%m%d"), "endDay": fin.strftime("%Y%m%d")}) or {}
            for x in d.get("dayList") or []:
                f = fecha_de(x.get("happenDay"))
                if not f:
                    continue
                hrv, rhr = num(x.get("avgSleepHrv")), num(x.get("rhr"))
                out[f] = limpia({
                    "hrv": round(hrv) if hrv and hrv > 0 else None,
                    "rhr": round(rhr) if rhr and rhr > 0 else None,
                    "hrvBase": round(x["sleepHrvBase"]) if (num(x.get("sleepHrvBase")) or 0) > 0 else None,
                    "load": round(x["trainingLoad"]) if (num(x.get("trainingLoad")) or 0) > 0 else None,
                })
            ini = fin + dt.timedelta(days=1)
            time.sleep(0.4)
        return {k: v for k, v in out.items() if v}

    def actividades(self, desde, hasta):
        out, pag = [], 1
        while True:
            d = self._pide("GET", "/activity/query", {"size": 100, "pageNumber": pag, "startDay": desde.strftime("%Y%m%d"), "endDay": hasta.strftime("%Y%m%d")}) or {}
            lista = d.get("dataList") or []
            for a in lista:
                x = actividad(a)
                if x:
                    out.append(x)
            if not lista or pag >= (d.get("totalPage") or 1):
                break
            pag += 1
            time.sleep(0.4)
        return out


def deporte(tipo):
    t = num(tipo) or 0
    if 100 <= t <= 103:
        return "car"
    if 200 <= t < 300:
        return "bic"
    if t in (300, 301):
        return "nat"
    if t == 402:
        return "fue"
    return "otr"


NOMBRES = {100: "Carrera", 101: "Cinta", 102: "Trail", 103: "Pista", 104: "Senderismo", 200: "Bici", 201: "Bici estática", 300: "Natación en piscina",
           301: "Aguas abiertas", 400: "Cardio", 401: "Cardio", 402: "Fuerza", 900: "Caminar", 903: "Elíptica", 904: "Yoga", 905: "Pilates"}


def actividad(a):
    if not isinstance(a, dict) or not a.get("labelId"):
        return None
    f = fecha_de(a.get("date"))
    seg = num(a.get("workoutTime")) or num(a.get("totalTime"))
    if not f or not seg or seg <= 0:
        return None
    hora = None
    ini = num(a.get("startTime"))
    if ini:
        zona = num(a.get("startTimezone"))
        off = dt.timedelta(minutes=15 * zona) if zona is not None else dt.datetime.now().astimezone().utcoffset()
        hora = (dt.datetime.fromtimestamp(ini, dt.timezone.utc) + off).strftime("%H:%M")
    dist, kcal, carga = num(a.get("distance")), num(a.get("calorie")), num(a.get("trainingLoad"))
    tipo = num(a.get("sportType"))
    return limpia({
        "id": str(a["labelId"]),
        "date": f,
        "time": hora,
        "sport": deporte(tipo),
        "title": (a.get("name") or "").strip() or NOMBRES.get(tipo),
        "min": round(seg / 60),
        "km": round(dist / 1000, 2) if dist and dist > 0 else None,
        "hr": round(a["avgHr"]) if (num(a.get("avgHr")) or 0) > 0 else None,
        "kcal": round(kcal / 1000) if kcal and kcal > 0 else None,  # COROS da calorías, no kilocalorías
        "tss": round(carga) if carga and carga > 0 else None,      # carga de entrenamiento de COROS
        "pw": round(a["avgPower"]) if (num(a.get("avgPower")) or 0) > 0 else None,
    })


# ---------------------------------------------------------------- sesión
def md5(texto):
    return hashlib.md5(texto.encode("utf-8")).hexdigest()


def conectar(interactivo=True, region=None):
    """Usa la sesión guardada; si caducó, vuelve a entrar con el acceso recordado o lo pide (solo a mano)."""
    s = lee_json(SESION) or {}
    if s.get("token") and s.get("region") in SERVIDORES:
        c = Coros(s["region"], s["token"], s.get("userId"))
        try:
            c._pide("GET", "/analyse/dayDetail/query", {"startDay": dt.date.today().strftime("%Y%m%d"), "endDay": dt.date.today().strftime("%Y%m%d")})
            return c
        except ErrorCoros as e:
            if e.codigo not in ("1019", "1030", "401", "403"):
                raise
    email, pwd = os.environ.get("COROS_EMAIL"), os.environ.get("COROS_PASSWORD")
    if email and pwd:
        return entrar(email, md5(pwd), region or s.get("region"), recordar=False)
    if s.get("email") and s.get("pwd"):
        return entrar(s["email"], s["pwd"], region or s.get("region"), recordar=True)
    if not interactivo:
        raise RuntimeError("la sesión de COROS ha caducado o no existe")
    print("Inicia sesión en COROS (solo la primera vez). Es la misma cuenta de la app de COROS.")
    email = input("Email: ").strip()
    pwd = md5(getpass.getpass("Contraseña: "))
    r = input("¿Recordar el acceso para que la tarea diaria vuelva a entrar sola si COROS cierra la sesión? [S/n] ").strip().lower()
    return entrar(email, pwd, region, recordar=r not in ("n", "no"))


def entrar(email, pwd_md5, region=None, recordar=False):
    ultimo = None
    for reg in ([region] if region in SERVIDORES else []) + [r for r in ("eu", "en") if r != region]:
        try:
            c = Coros(reg).entra(email, pwd_md5)
            c._pide("GET", "/analyse/dayDetail/query", {"startDay": dt.date.today().strftime("%Y%m%d"), "endDay": dt.date.today().strftime("%Y%m%d")})
        except ErrorCoros as e:
            ultimo = e
            continue
        s = {"region": reg, "token": c.token, "userId": c.usuario}
        if recordar:
            s.update(email=email, pwd=pwd_md5)
        guarda_privado(SESION, s)
        return c
    raise RuntimeError(f"no se pudo entrar en COROS ({ultimo}). Revisa el email y la contraseña")


# ---------------------------------------------------------------- archivo
def leer(ruta):
    o = lee_json(ruta)
    if isinstance(o, dict) and o.get("source") == "coros-pulso":
        return o
    return {"source": "coros-pulso", "version": 1, "days": {}, "activities": []}


def escribir(ruta, o):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, ruta)


def descargar(c, dias, carpeta, mostrar=True):
    ruta = carpeta / ARCHIVO
    o = leer(ruta)
    hoy = dt.date.today()
    desde = hoy - dt.timedelta(days=dias - 1)
    if mostrar:
        print("  VFC y pulso en reposo…")
    nd = c.dias(desde, hoy)
    for f, v in nd.items():
        o["days"].setdefault(f, {}).update(v)
    if mostrar:
        print("  Actividades…")
    acts = {a["id"]: a for a in o.get("activities") or [] if isinstance(a, dict) and a.get("id")}
    for a in c.actividades(desde, hoy):
        acts[a["id"]] = a
    corte = (hoy - dt.timedelta(days=DIAS_GUARDADOS)).isoformat()
    o["days"] = {k: v for k, v in sorted(o["days"].items()) if k >= corte}
    o["activities"] = sorted((a for a in acts.values() if a.get("date", "") >= corte), key=lambda a: (a["date"], a.get("time", "")))
    ahora = dt.datetime.now().isoformat(timespec="seconds")
    o.update({"version": 1, "generated": ahora, "status": {"ok": True, "last": ahora, "days": len(nd)}})
    escribir(ruta, o)
    return o, len(nd)


def marca_error(carpeta, motivo):
    ruta = carpeta / ARCHIVO
    o = leer(ruta)
    o["status"] = {"ok": False, "last": dt.datetime.now().isoformat(timespec="seconds"), "error": motivo}
    escribir(ruta, o)


# ---------------------------------------------------------------- GitHub (para el móvil)
def gh_cfg():
    return lee_json(CONFIG_GH)


def gh(cfg, metodo, ruta, cuerpo=None):
    url = f"{GH_API}/repos/{cfg['owner']}/{cfg['repo']}" + (f"/{ruta}" if ruta else "")
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo, headers={
        "Authorization": f"Bearer {cfg['token']}", "Accept": "application/vnd.github+json",
        "User-Agent": "pulso-coros", **({"Content-Type": "application/json"} if datos else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, None


def gh_sube(cfg, nombre, contenido, carpeta_repo="entrada"):
    ruta = f"contents/{carpeta_repo}/" + urllib.parse.quote(nombre)
    st, o = gh(cfg, "GET", ruta)
    sha = o.get("sha") if st == 200 and isinstance(o, dict) else None
    cuerpo = {"message": f"Pulso · {carpeta_repo}/{nombre} · script", "content": base64.b64encode(contenido).decode()}
    if sha:
        cuerpo["sha"] = sha
    st, _ = gh(cfg, "PUT", ruta, cuerpo)
    if st == 401:
        raise RuntimeError("la clave de GitHub no es válida o ha caducado (vuelve a ejecutar --github)")
    if st == 403:
        raise RuntimeError("la clave de GitHub no tiene permiso de escritura (Contents: Read and write)")
    if st not in (200, 201):
        raise RuntimeError(f"GitHub respondió {st} al subir {nombre}")


def recorta(o, dias):
    corte = (dt.date.today() - dt.timedelta(days=dias)).isoformat()
    return dict(o, days={k: v for k, v in o.get("days", {}).items() if k >= corte},
                activities=[a for a in o.get("activities", []) if a.get("date", "") >= corte])


def subir(carpeta):
    """Sube a entrada/ del repositorio lo nuevo de la carpeta. Devuelve cuántos archivos subió."""
    cfg = gh_cfg()
    if not cfg:
        return 0
    hechos = cfg.setdefault("subidos", {})
    n = 0
    for f in sorted(carpeta.iterdir()):
        if not f.is_file() or not SUBIBLES.match(f.name):
            continue
        marca = f"{int(f.stat().st_mtime)}:{f.stat().st_size}"
        if hechos.get(f.name) == marca:
            continue
        if f.name == ARCHIVO:
            o = json.loads(f.read_text(encoding="utf-8"))
            contenido = json.dumps(o if not cfg.get("completo") else recorta(o, DIAS_SUBIDA), ensure_ascii=False).encode()
        else:
            contenido = f.read_bytes()
        gh_sube(cfg, f.name, contenido)
        hechos[f.name] = marca
        if f.name == ARCHIVO:
            cfg["completo"] = True
        n += 1
    guarda_privado(CONFIG_GH, cfg)
    return n


def configurar_github(carpeta):
    print("Conecta el repositorio privado de GitHub de este perfil de Pulso.")
    owner = input("Usuario de GitHub: ").strip().lstrip("@")
    repo = input("Repositorio: ").strip()
    token = getpass.getpass("Clave de acceso (github_pat_…): ").strip()
    cfg = {"owner": owner, "repo": repo, "token": token}
    st, o = gh(cfg, "GET", "")
    if st == 401:
        raise SystemExit("La clave no es válida.")
    if st != 200:
        raise SystemExit(f"No encuentro {owner}/{repo}, o la clave no tiene acceso a ese repositorio.")
    if not o.get("private"):
        raise SystemExit("Ese repositorio es público: hazlo privado antes de subir tus datos.")
    guarda_privado(CONFIG_GH, cfg)
    n = subir(carpeta)
    print(f"Conectado a {owner}/{repo}. Subidos {n} archivos. Desde ahora, cada descarga se sube sola.")


# ---------------------------------------------------------------- tarea programada
def python_sin_ventana():
    exe = Path(sys.executable)
    if platform.system() == "Windows" and exe.name.lower() == "python.exe" and (exe.parent / "pythonw.exe").exists():
        return str(exe.parent / "pythonw.exe")
    return str(exe)


def plist_texto(py, script, carpeta, horas):
    intervalos = "".join(f"\n      <dict><key>Hour</key><integer>{h}</integer><key>Minute</key><integer>{m}</integer></dict>" for h, m in horas)
    args = "".join(f"\n      <string>{x}</string>" for x in [py, str(script), "--diario", "--carpeta", str(carpeta)])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
  <dict>
    <key>Label</key><string>{ETIQUETA}</string>
    <key>ProgramArguments</key>
    <array>{args}
    </array>
    <key>StartCalendarInterval</key>
    <array>{intervalos}
    </array>
    <key>StandardOutPath</key><string>{carpeta / 'coros-pulso-tarea.log'}</string>
    <key>StandardErrorPath</key><string>{carpeta / 'coros-pulso-tarea.log'}</string>
  </dict>
</plist>
"""


def instalar(carpeta, horas):
    script = carpeta / "coros_a_pulso.py"
    if Path(__file__).resolve() != script.resolve():
        shutil.copy2(Path(__file__).resolve(), script)  # copia estable: puedes borrar la de Descargas
    py, so = python_sin_ventana(), platform.system()
    texto_horas = " y ".join(f"{h}:{m:02d}" for h, m in horas)
    if so == "Darwin":
        plist = Path.home() / "Library" / "LaunchAgents" / f"{ETIQUETA}.plist"
        plist.parent.mkdir(parents=True, exist_ok=True)
        plist.write_text(plist_texto(py, script, carpeta, horas), encoding="utf-8")
        subprocess.run(["launchctl", "unload", str(plist)], capture_output=True)
        r = subprocess.run(["launchctl", "load", "-w", str(plist)], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"No se pudo programar la tarea: {r.stderr.strip()}")
        return f"Programado cada día a las {texto_horas} (si el Mac está dormido, se ejecuta al despertar)."
    if so == "Windows":
        for h, m in horas:
            nombre = f"Pulso COROS {h:02d}{m:02d}"
            tr = f'"{py}" "{script}" --diario --carpeta "{carpeta}"'
            r = subprocess.run(["schtasks", "/Create", "/F", "/SC", "DAILY", "/TN", nombre, "/ST", f"{h:02d}:{m:02d}", "/TR", tr], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"No se pudo programar la tarea: {(r.stderr or r.stdout).strip()}")
        return f"Programado cada día a las {texto_horas} con el Programador de tareas de Windows."
    if not shutil.which("crontab"):
        return ("No encuentro cron en este equipo. Programa a mano este comando cada día:\n"
                f'  "{py}" "{script}" --diario --carpeta "{carpeta}"')
    actual = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    lineas = [l for l in actual.splitlines() if "# pulso-coros" not in l]
    for h, m in horas:
        lineas.append(f'{m} {h} * * * "{py}" "{script}" --diario --carpeta "{carpeta}" >> "{carpeta / "coros-pulso-tarea.log"}" 2>&1 # pulso-coros')
    subprocess.run(["crontab", "-"], input="\n".join(lineas) + "\n", text=True, check=True)
    return f"Programado cada día a las {texto_horas} con cron."


def desinstalar():
    so = platform.system()
    if so == "Darwin":
        plist = Path.home() / "Library" / "LaunchAgents" / f"{ETIQUETA}.plist"
        if plist.exists():
            subprocess.run(["launchctl", "unload", str(plist)], capture_output=True)
            plist.unlink()
        return "Tarea quitada."
    if so == "Windows":
        r = subprocess.run(["schtasks", "/Query", "/FO", "CSV", "/NH"], capture_output=True, text=True)
        for linea in r.stdout.splitlines():
            nombre = linea.split(",")[0].strip('"').lstrip("\\")
            if nombre.startswith("Pulso COROS"):
                subprocess.run(["schtasks", "/Delete", "/F", "/TN", nombre], capture_output=True)
        return "Tarea quitada."
    if shutil.which("crontab"):
        actual = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        lineas = [l for l in actual.splitlines() if "# pulso-coros" not in l]
        subprocess.run(["crontab", "-"], input="\n".join(lineas) + ("\n" if lineas else ""), text=True)
    return "Tarea quitada."


def horas_de(texto):
    out = []
    for x in texto.split(","):
        h, _, m = x.strip().partition(":")
        h, m = int(h), int(m or 0)
        if not (0 <= h <= 23 and 0 <= m <= 59):
            raise SystemExit(f"Hora no válida: {x}")
        out.append((h, m))
    return out


def sube_y_anota(carpeta):
    if not gh_cfg():
        return
    try:
        n = subir(carpeta)
        if n:
            anota(carpeta, f"GitHub: {n} archivo{'s' if n != 1 else ''} subido{'s' if n != 1 else ''}")
    except urllib.error.URLError:
        anota(carpeta, "GitHub: sin conexión; se subirá en la próxima ejecución")
    except Exception as e:
        anota(carpeta, f"GitHub: ERROR: {e}")


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser(description="Trae tus datos de COROS a Pulso.")
    ap.add_argument("dias", nargs="?", type=int, default=None, help="días hacia atrás (por defecto 60; 5 en modo diario)")
    ap.add_argument("--diario", action="store_true", help="modo automático: sin preguntas, últimos 5 días")
    ap.add_argument("--instalar", action="store_true", help="iniciar sesión, descargar 60 días y programarlo cada día")
    ap.add_argument("--desinstalar", action="store_true", help="quitar la tarea programada")
    ap.add_argument("--github", action="store_true", help="conectar el repositorio privado de GitHub (para el móvil)")
    ap.add_argument("--olvidar", action="store_true", help="borrar la sesión y el acceso guardados")
    ap.add_argument("--carpeta", default=str(CARPETA), help="carpeta de Pulso (por defecto ~/Pulso)")
    ap.add_argument("--horas", default="07:40,21:40", help="horas de la tarea al instalar, p. ej. 07:40,21:40")
    ap.add_argument("--region", choices=sorted(SERVIDORES), default=None, help="servidor de COROS (eu o en); por defecto lo detecta")
    a = ap.parse_args()
    carpeta = Path(a.carpeta).expanduser().resolve()

    if a.desinstalar:
        print(desinstalar())
        return
    if a.olvidar:
        try:
            SESION.unlink()
        except OSError:
            pass
        print("Sesión y acceso de COROS borrados de este ordenador.")
        return
    carpeta.mkdir(parents=True, exist_ok=True)
    if a.github:
        configurar_github(carpeta)
        return
    dias = a.dias or (5 if a.diario else 60)

    if a.diario:
        try:
            c = conectar(interactivo=False, region=a.region)
            o, n = descargar(c, dias, carpeta, mostrar=False)
            anota(carpeta, f"OK: {n} días actualizados · {len(o['activities'])} actividades guardadas")
        except Exception as e:
            marca_error(carpeta, str(e))
            anota(carpeta, f"ERROR: {e}. Ejecuta el script a mano una vez para volver a iniciar sesión.")
            sube_y_anota(carpeta)
            sys.exit(1)
        sube_y_anota(carpeta)
        return

    try:
        c = conectar(interactivo=True, region=a.region)
    except RuntimeError as e:
        raise SystemExit(f"Error: {e}.")
    print(f"Descargando {dias} días de COROS en {carpeta}…")
    o, n = descargar(c, dias, carpeta)
    con_vfc = sum(1 for d in o["days"].values() if "hrv" in d)
    anota(carpeta, f"OK: {n} días con datos · {con_vfc} noches con VFC · {len(o['activities'])} actividades")
    sube_y_anota(carpeta)
    if a.instalar:
        print(instalar(carpeta, horas_de(a.horas)))
        print(f"\nÚltimo paso, en Pulso: Ajustes > Conexiones > Elegir carpeta > {carpeta}")
        if not gh_cfg():
            print("¿Usas Pulso también en el móvil? Ejecuta una vez:  python3 coros_a_pulso.py --github")
    else:
        print(f"\nListo: {carpeta / ARCHIVO}. Si Pulso tiene conectada esa carpeta, lo importa solo;"
              " si no, arrastra el archivo a la app.")


if __name__ == "__main__":
    main()
