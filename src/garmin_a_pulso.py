#!/usr/bin/env python3
"""
garmin_a_pulso.py · Trae tus datos de Garmin Connect a Pulso, cada día y sin tocar nada.

Qué descarga:
  - Por día: sueño (total, fases, puntuación, horario), VFC/HRV con tu rango normal,
    FC en reposo, Body Battery, estrés, pasos, kcal, Training Readiness, SpO2, respiración
    y VO2máx (carrera y bici). También las predicciones de carrera de Garmin (5K a maratón).
  - Peso y % de grasa si te pesas con una báscula Garmin.
  - Tus actividades (natación, bici, carrera, fuerza…), para tener las sesiones al día
    aunque no exportes de TrainingPeaks. Pulso no las duplica con las de TrainingPeaks.
  - El detalle de cada actividad (gráficas de FC, ritmo, potencia, altitud y cadencia, y
    las vueltas) en la subcarpeta «actividades». Pulso lo enseña al pulsar una sesión.

Todo se guarda en la carpeta Pulso (por defecto, «Pulso» dentro de tu carpeta personal),
en garmin-pulso.json. Cada ejecución añade los días nuevos sin borrar los anteriores.
En Pulso: Ajustes > Conexiones > Elegir carpeta, y la app lo importa sola al abrirse.
Si usas Pulso en el móvil con la sincronización de GitHub, configúralo con --github:
tras cada descarga sube los datos (y los CSV de TrainingPeaks que dejes en la carpeta)
a tu repositorio privado, y Pulso los recoge en cualquier dispositivo.

Requisitos (una vez):   pip install garminconnect

Uso:
  python garmin_a_pulso.py --instalar      Inicia sesión, descarga 60 días y lo programa
                                           cada día a las 7:30 y a las 21:30. Lo normal.
  python garmin_a_pulso.py                 Descarga los últimos 60 días ahora.
  python garmin_a_pulso.py 120             Descarga los últimos 120 días.
  python garmin_a_pulso.py --diario        Lo que hace la tarea programada: últimos 4 días,
                                           sin preguntar nada.
  python garmin_a_pulso.py --desinstalar   Quita la tarea programada.
  python garmin_a_pulso.py --github        Conecta tu repositorio privado de GitHub (una vez).
  Opciones: --carpeta RUTA (otra carpeta) · --horas 07:30,21:30 (otras horas al instalar)

La primera vez pide el email y la contraseña de Garmin Connect (y el código MFA si lo
tienes). Las credenciales no se guardan: solo los tokens de sesión, en ~/.garminconnect.
Si algún día la sesión caduca, la tarea lo anota y Pulso te avisa: vuelve a ejecutar
el script a mano una vez.

Usa la librería no oficial `garminconnect`. Si Garmin cambia algo y deja de ir:
  pip install -U garminconnect
"""
import argparse
import base64
import datetime as dt
import getpass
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

TOKENS = str(Path.home() / ".garminconnect")
CARPETA = Path.home() / "Pulso"
ARCHIVO = "garmin-pulso.json"
LOG = "garmin-pulso.log"
DIAS_GUARDADOS = 400
ETIQUETA = "com.pulso.garmin"
CONFIG_GH = Path.home() / ".pulso-github.json"
GH_API = os.environ.get("PULSO_GH_API", "https://api.github.com")
DIAS_SUBIDA = 21
SUBIBLES = re.compile(r"^(garmin-pulso\.json|pulso-menu[^/]*\.json|[^/]+\.csv)$", re.I)


# ---------------------------------------------------------------- utilidades
def seguro(fn, *args):
    """Llama a la API y devuelve None si ese dato no existe o falla."""
    try:
        return fn(*args)
    except Exception:
        return None


def minutos(seg):
    return round(seg / 60) if isinstance(seg, (int, float)) and seg > 0 else None


def hora_local(ms):
    if not isinstance(ms, (int, float)):
        return None
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%H:%M")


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


# ---------------------------------------------------------------- Garmin
def conectar(interactivo=True):
    """Entra con los tokens guardados; si no hay o caducaron, pide credenciales (solo a mano)."""
    try:
        from garminconnect import Garmin
    except ImportError:
        raise SystemExit("Falta la librería. Instálala con:  pip install garminconnect")
    try:
        g = Garmin()
        g.login(TOKENS)
        return g
    except Exception as e:
        if not interactivo:
            raise RuntimeError(f"la sesión de Garmin ha caducado o no existe ({type(e).__name__})")
    print("Inicia sesión en Garmin Connect (solo la primera vez).")
    email = input("Email: ").strip()
    pwd = getpass.getpass("Contraseña: ")
    g = Garmin(email, pwd, prompt_mfa=lambda: input("Código MFA: ").strip())
    g.login(TOKENS)
    return g


def dia(g, fecha):
    out = {}
    s = seguro(g.get_sleep_data, fecha) or {}
    dto = s.get("dailySleepDTO") or {}
    if dto.get("sleepTimeSeconds"):
        scores = dto.get("sleepScores") or {}
        out.update({
            "sleepMin": minutos(dto.get("sleepTimeSeconds")),
            "deepMin": minutos(dto.get("deepSleepSeconds")),
            "lightMin": minutos(dto.get("lightSleepSeconds")),
            "remMin": minutos(dto.get("remSleepSeconds")),
            "awakeMin": minutos(dto.get("awakeSleepSeconds")),
            "sleepScore": (scores.get("overall") or {}).get("value"),
            "bedtime": hora_local(dto.get("sleepStartTimestampLocal")),
            "wake": hora_local(dto.get("sleepEndTimestampLocal")),
            "spo2": dto.get("averageSpO2Value") or dto.get("avgSpO2"),
            "resp": dto.get("averageRespirationValue"),
            "skinT": dto.get("avgSkinTempDeviationC"),
        })
    h = seguro(g.get_hrv_data, fecha) or {}
    hs = h.get("hrvSummary") or {}
    base = hs.get("baseline") or {}
    out.update({
        "hrv": hs.get("lastNightAvg"),
        "hrvWeek": hs.get("weeklyAvg"),
        "hrvStatus": hs.get("status"),
        "hrvLo": base.get("balancedLow"),
        "hrvHi": base.get("balancedUpper"),
    })
    st = seguro(g.get_stats, fecha) or {}
    out.update({
        "rhr": st.get("restingHeartRate"),
        "stress": st.get("averageStressLevel") if (st.get("averageStressLevel") or -1) >= 0 else None,
        "bbHigh": st.get("bodyBatteryHighestValue"),
        "bbLow": st.get("bodyBatteryLowestValue"),
        "steps": st.get("totalSteps"),
        "kcalTotal": st.get("totalKilocalories"),
        "kcalActive": st.get("activeKilocalories"),
    })
    mm = seguro(g.get_max_metrics, fecha)
    mm = mm[0] if isinstance(mm, list) and mm else mm if isinstance(mm, dict) else {}
    gen, cyc = (mm.get("generic") or {}), (mm.get("cycling") or {})
    out.update({
        "vo2run": gen.get("vo2MaxPreciseValue") or gen.get("vo2MaxValue"),
        "vo2bike": cyc.get("vo2MaxPreciseValue") or cyc.get("vo2MaxValue"),
    })
    tr = seguro(g.get_training_readiness, fecha)
    if isinstance(tr, list) and tr:
        ult = sorted(tr, key=lambda x: str(x.get("timestamp") or ""))[-1]
        out.update({"readiness": ult.get("score"), "readinessLevel": ult.get("level")})
    return limpia(out)


def deporte(tipo):
    t = (tipo or "").lower()
    if "swim" in t:
        return "nat"
    if "cycl" in t or "bik" in t or "ride" in t:
        return "bic"
    if "run" in t:
        return "car"
    if "strength" in t or "fitness_equipment" in t:
        return "fue"
    return "otr"


RESUMEN = {"maxHR": ("hrMax", 0), "elevationGain": ("up", 0), "elevationLoss": ("dn", 0), "maxSpeed": ("vMax", 2), "averageSpeed": ("v", 2),
           "movingDuration": ("mov", 0), "elapsedDuration": ("el", 0), "averageRunningCadenceInStepsPerMinute": ("cad", 0),
           "averageBikingCadenceInRevPerMinute": ("cad", 0), "maxPower": ("pwMax", 0), "normPower": ("np", 0), "aerobicTrainingEffect": ("te", 1),
           "anaerobicTrainingEffect": ("ane", 1), "trainingEffectLabel": ("teLabel", None), "minTemperature": ("tmin", 0), "maxTemperature": ("tmax", 0),
           "averageSwolf": ("swolf", 0), "activeLengths": ("lengths", 0), "poolLength": ("pool", 0), "avgStrideLength": ("stride", 2),
           "avgGroundContactTime": ("gct", 0), "avgVerticalOscillation": ("vo", 1), "waterEstimated": ("sweat", 0), "intensityFactor": ("if", 2),
           "avgRespirationRate": ("resp", 0), "differenceBodyBattery": ("bb", 0), "lapCount": ("laps", 0)}


def resumen(a):
    out = {}
    for k, (n, dec) in RESUMEN.items():
        v = a.get(k)
        if isinstance(v, (int, float)) and v != 0 and n not in out:
            out[n] = round(v, dec) if dec else round(v)
        elif dec is None and isinstance(v, str) and v:
            out[n] = v
    return out


CLAVES = {"sumDuration": "t", "directTimestamp": "ts", "directHeartRate": "hr", "directSpeed": "v", "directPower": "pw",
          "directElevation": "alt", "directRunCadence": "cad", "directBikeCadence": "cad", "sumDistance": "d"}


EF_P = [5, 15, 30, 60, 120, 300, 600, 1200, 1800, 3600, 5400, 7200]
EF_R = [400, 1000, 1609, 5000, 10000, 21097, 42195]


def esfuerzos(deporte_, s):
    """Mejores esfuerzos (potencia por duración, tiempo por distancia) y desacoplamiento aeróbico.
    Misma lógica que effortsOf() de la app."""
    num = lambda x: isinstance(x, (int, float))
    t = s.get("t") or []
    idx = []
    for i, v in enumerate(t):
        if num(v) and (not idx or v > t[idx[-1]]):
            idx.append(i)
    if len(idx) < 20:
        return None
    T = [t[i] for i in idx]
    difs = sorted(T[k + 1] - T[k] for k in range(len(T) - 1))
    paso = difs[len(difs) // 2] or 1
    col = lambda k: [(s[k][i] if i < len(s[k]) and num(s[k][i]) else None) for i in idx] if s.get(k) else None
    P, V, H, D = col("pw"), col("v"), col("hr"), col("d")
    dur = T[-1] - T[0]
    out = {"v": 1}
    if deporte_ == "bic" and P and any(x and x > 0 for x in P):
        E = [0.0]
        for k in range(1, len(T)):
            E.append(E[-1] + (P[k] if P[k] and P[k] > 0 else 0) * (T[k] - T[k - 1]))
        pp, prev = {}, None
        for W in EF_P:
            if W < 2 * paso or W > dur + paso:
                continue
            best, j = 0, 0
            for k in range(1, len(T)):
                while j < k - 1 and T[k] - T[j + 1] >= W - paso:
                    j += 1
                span = T[k] - T[j]
                if W - paso <= span <= W * 1.25 + paso:
                    best = max(best, (E[k] - E[j]) / span)
            if best > 0:
                b = round(best) if prev is None else min(round(best), prev)
                pp[str(W)] = prev = b
        if pp:
            out["p"] = pp
    Dc = None
    if D and any(x and x > 0 for x in D):
        Dc, ult = [], 0
        for x in D:
            if x is not None and x >= ult:
                ult = x
            Dc.append(ult)
    elif V and any(x and x > 0 for x in V):
        Dc = [0.0]
        for k in range(1, len(T)):
            Dc.append(Dc[-1] + (V[k] if V[k] and V[k] > 0 else 0) * (T[k] - T[k - 1]))
    if deporte_ == "car" and Dc:
        rr, tot = {}, Dc[-1] - Dc[0]
        for Dist in EF_R:
            if Dist > tot * 1.001:
                continue
            best, j = None, 0
            for k in range(1, len(T)):
                while j < k - 1 and Dc[k] - Dc[j + 1] >= Dist:
                    j += 1
                dd = Dc[k] - Dc[j]
                if Dist <= dd <= Dist * 1.2 + 50:
                    tm = (T[k] - T[j]) * Dist / dd
                    if tm / Dist * 1000 >= 140 and (best is None or tm < best):
                        best = tm
            if best:
                rr[str(Dist)] = round(best)
        prev = None
        for Dist in EF_R:
            k = str(Dist)
            if k in rr:
                if prev is not None and rr[k] / Dist < prev:
                    rr[k] = round(prev * Dist)
                prev = rr[k] / Dist
        if rr:
            out["r"] = rr
    O = P if deporte_ == "bic" and P and sum(1 for x in P if x and x > 0) > len(T) * 0.6 else V
    if deporte_ in ("car", "bic") and H and O and dur >= (3500 if deporte_ == "bic" else 2640):
        ini = T[0] + min(600, dur * 0.15)
        mid = ini + (T[-1] - ini) / 2
        acc, tw, bloques = [[0, 0], [0, 0]], [0, 0], {}
        for k in range(1, len(T)):
            h, o, d = H[k], O[k], T[k] - T[k - 1]
            if not (h and h > 60) or not (o and o > 0) or T[k] < ini or d > 30:
                continue
            m = 0 if T[k] < mid else 1
            acc[m][0] += o * d
            acc[m][1] += h * d
            tw[m] += d
            b = bloques.setdefault(int((T[k] - ini) // 60), [0, 0])
            b[0] += o * d
            b[1] += d
        bm = [b[0] / b[1] for b in bloques.values() if b[1] >= 30]
        cv = 1
        if len(bm) >= 10:
            med = sum(bm) / len(bm)
            cv = (sum((x - med) ** 2 for x in bm) / len(bm)) ** 0.5 / med
        o1 = acc[0][0] / tw[0] if tw[0] else 0
        o2 = acc[1][0] / tw[1] if tw[1] else 0
        if acc[0][1] and acc[1][1] and cv < (0.22 if deporte_ == "bic" else 0.12) and o1 and abs(o2 / o1 - 1) < 0.1:
            e1, e2 = acc[0][0] / acc[0][1], acc[1][0] / acc[1][1]
            out["dec"] = round((e1 - e2) / e1 * 100, 1)
            out["decK"] = "pw" if O is P else "v"
    return out


def detalle(g, aid, deporte_=None):
    """Series (submuestreadas a ~600 puntos), vueltas y mejores esfuerzos de una actividad. Sin GPS."""
    det = seguro(g.get_activity_details, aid, 2000, 0) or {}
    idx = {m.get("metricsIndex"): CLAVES[m["key"]] for m in det.get("metricDescriptors") or [] if m.get("key") in CLAVES}
    filas = [x.get("metrics") or [] for x in det.get("activityDetailMetrics") or []]
    ef = None
    if deporte_ in ("car", "bic") and filas:
        completa = {}
        for i, k in idx.items():
            if k not in completa:
                completa[k] = [(f[i] if i < len(f) else None) for f in filas]
        if "t" not in completa and "ts" in completa:
            t0 = next((v for v in completa["ts"] if v), 0)
            completa["t"] = [((v - t0) / 1000) if v else None for v in completa["ts"]]
        try:
            ef = esfuerzos(deporte_, completa)
        except (TypeError, ValueError, ZeroDivisionError):
            ef = None
    paso = max(1, -(-len(filas) // 600))
    serie = {}
    for i, k in idx.items():
        if k in serie and k != "cad":
            continue
        vals = [(f[i] if i < len(f) else None) for f in filas[::paso]]
        vals = [round(v, 2) if isinstance(v, (int, float)) else None for v in vals]
        if any(v not in (None, 0) for v in vals):
            serie[k] = vals
    if "t" not in serie and "ts" in serie:
        t0 = next((v for v in serie["ts"] if v), 0)
        serie["t"] = [round((v - t0) / 1000) if v else None for v in serie["ts"]]
    serie.pop("ts", None)
    vueltas = []
    for l in (seguro(g.get_activity_splits, aid) or {}).get("lapDTOs") or []:
        num = lambda k, d=0: round(l[k], d) if isinstance(l.get(k), (int, float)) and l[k] else None
        vueltas.append(limpia({"dur": num("duration"), "dist": num("distance"), "hr": num("averageHR"), "hrMax": num("maxHR"),
                               "v": num("averageSpeed", 2), "pw": num("averagePower"), "cad": num("averageRunCadence") or num("averageBikeCadence"),
                               "up": num("elevationGain"), "dn": num("elevationLoss")}))
    if not serie and not vueltas:
        return None
    o = {"id": str(aid), "s": serie, "laps": vueltas}
    if ef:
        o["ef"] = ef
    return o


def detalles(g, carpeta, ids, mostrar=True):
    """ids: lista de (id, deporte). Devuelve {id: esfuerzos} de las que los tienen."""
    sub = carpeta / "actividades"
    sub.mkdir(exist_ok=True)
    efs = {}
    for aid, _ in ids:
        f = sub / f"{aid}.json"
        if f.exists():
            try:
                ef = json.loads(f.read_text(encoding="utf-8")).get("ef")
                if ef:
                    efs[aid] = ef
            except (OSError, ValueError):
                pass
    nuevos = [(i, dep) for i, dep in ids if not (sub / f"{i}.json").exists()][:60]
    for n, (aid, dep) in enumerate(nuevos, 1):
        d = detalle(g, aid, dep)
        if d:
            (sub / f"{aid}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            if d.get("ef"):
                efs[aid] = d["ef"]
        if mostrar:
            print(f"\r  detalle de actividades {n}/{len(nuevos)}", end="", flush=True)
        time.sleep(0.3)
    if mostrar and nuevos:
        print()
    return efs


def actividades(g, desde, hasta):
    lista = seguro(g.get_activities_by_date, desde, hasta) or []
    out = []
    for a in lista:
        if not isinstance(a, dict) or not a.get("activityId"):
            continue
        ini = str(a.get("startTimeLocal") or "")
        dur = a.get("duration") or a.get("movingDuration")
        if len(ini) < 10 or not isinstance(dur, (int, float)) or dur <= 0:
            continue
        dist = a.get("distance")
        zonas = [round((a.get(f"hrTimeInZone_{i}") or 0) / 60, 1) for i in range(1, 6)]
        out.append(limpia({
            "id": str(a["activityId"]),
            "date": ini[:10],
            "time": ini[11:16] or None,
            "sport": deporte((a.get("activityType") or {}).get("typeKey")),
            "title": a.get("activityName"),
            "min": round(dur / 60),
            "km": round(dist / 1000, 2) if isinstance(dist, (int, float)) and dist > 0 else None,
            "hr": round(a["averageHR"]) if isinstance(a.get("averageHR"), (int, float)) else None,
            "kcal": round(a["calories"]) if isinstance(a.get("calories"), (int, float)) else None,
            "tss": round(a["trainingStressScore"], 1) if isinstance(a.get("trainingStressScore"), (int, float)) else None,
            "pw": round(a["avgPower"]) if isinstance(a.get("avgPower"), (int, float)) else None,
            "load": round(a["activityTrainingLoad"]) if isinstance(a.get("activityTrainingLoad"), (int, float)) else None,
            "hz": zonas if any(zonas) else None,
            "det": resumen(a) or None,
        }))
    return out


# ---------------------------------------------------------------- archivo
def leer(ruta):
    try:
        o = json.loads(ruta.read_text(encoding="utf-8"))
        if o.get("source") == "garmin-pulso":
            return o
    except (OSError, ValueError):
        pass
    return {"source": "garmin-pulso", "version": 2, "days": {}, "activities": []}


def escribir(ruta, o):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, ruta)


def descargar(g, dias, carpeta, mostrar=True):
    ruta = carpeta / ARCHIVO
    o = leer(ruta)
    hoy = dt.date.today()
    fechas = [(hoy - dt.timedelta(days=i)).isoformat() for i in range(dias - 1, -1, -1)]
    nuevos = 0
    for i, f in enumerate(fechas, 1):
        d = dia(g, f)
        if d:
            o["days"].setdefault(f, {}).update(d)
            nuevos += 1
        if mostrar:
            print(f"\r  {i}/{dias}  {f}", end="", flush=True)
        time.sleep(0.25)  # sin prisas: evita que Garmin corte por exceso de peticiones
    if mostrar:
        print()
    bc = seguro(g.get_body_composition, fechas[0], fechas[-1]) or {}
    for e in bc.get("dateWeightList") or []:
        f, w = e.get("calendarDate"), e.get("weight")
        if f and isinstance(w, (int, float)) and w > 0:
            o["days"].setdefault(f, {})["weight"] = round(w / 1000, 1)
            if isinstance(e.get("bodyFat"), (int, float)):
                o["days"][f]["bodyFat"] = round(e["bodyFat"], 1)
    pr = seguro(g.get_race_predictions)
    pr = pr[-1] if isinstance(pr, list) and pr else pr if isinstance(pr, dict) else {}
    tiempos = {k: pr.get(c) for k, c in (("t5k", "time5K"), ("t10k", "time10K"), ("half", "timeHalfMarathon"), ("mar", "timeMarathon"))}
    if any(isinstance(v, (int, float)) and v > 0 for v in tiempos.values()):
        o["predictions"] = limpia(dict(tiempos, date=hoy.isoformat()))
    acts = {a["id"]: a for a in o.get("activities") or [] if isinstance(a, dict) and a.get("id")}
    nuevas = actividades(g, fechas[0], fechas[-1])
    for a in nuevas:
        viejo = acts.get(a["id"]) or {}
        if viejo.get("ef") and not a.get("ef"):
            a["ef"] = viejo["ef"]
        acts[a["id"]] = a
    efs = detalles(g, carpeta, [(a["id"], a.get("sport")) for a in nuevas], mostrar)
    for aid, ef in efs.items():
        if aid in acts:
            acts[aid]["ef"] = ef
    corte = (hoy - dt.timedelta(days=DIAS_GUARDADOS)).isoformat()
    o["days"] = {k: v for k, v in sorted(o["days"].items()) if k >= corte}
    o["activities"] = sorted((a for a in acts.values() if a.get("date", "") >= corte), key=lambda a: (a["date"], a.get("time", "")))
    o.update({"version": 2, "generated": dt.datetime.now().isoformat(timespec="seconds"),
              "status": {"ok": True, "last": dt.datetime.now().isoformat(timespec="seconds"), "days": nuevos}})
    escribir(ruta, o)
    return o, nuevos


def marca_error(carpeta, motivo):
    ruta = carpeta / ARCHIVO
    o = leer(ruta)
    o["status"] = {"ok": False, "last": dt.datetime.now().isoformat(timespec="seconds"), "error": motivo}
    escribir(ruta, o)


# ---------------------------------------------------------------- GitHub (para el móvil)
def gh_cfg():
    try:
        return json.loads(CONFIG_GH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def gh_guarda(cfg):
    CONFIG_GH.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    try:
        os.chmod(CONFIG_GH, 0o600)
    except OSError:
        pass


def gh(cfg, metodo, ruta, cuerpo=None):
    url = f"{GH_API}/repos/{cfg['owner']}/{cfg['repo']}" + (f"/{ruta}" if ruta else "")
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo, headers={
        "Authorization": f"Bearer {cfg['token']}", "Accept": "application/vnd.github+json",
        "User-Agent": "pulso-garmin", **({"Content-Type": "application/json"} if datos else {})})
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
    sub = carpeta / "actividades"
    if sub.is_dir():
        for f in sorted(sub.glob("*.json")):
            clave = "actividades/" + f.name
            if hechos.get(clave):
                continue
            gh_sube(cfg, f.name, f.read_bytes(), "actividades")
            hechos[clave] = 1
            n += 1
    gh_guarda(cfg)
    return n


def configurar_github(carpeta):
    print("Conecta tu repositorio privado de GitHub (el mismo que usas en Pulso).")
    owner = input("Usuario de GitHub: ").strip().lstrip("@")
    repo = input("Repositorio [pulso-datos]: ").strip() or "pulso-datos"
    token = getpass.getpass("Clave de acceso (github_pat_…): ").strip()
    cfg = {"owner": owner, "repo": repo, "token": token}
    st, o = gh(cfg, "GET", "")
    if st == 401:
        raise SystemExit("La clave no es válida.")
    if st != 200:
        raise SystemExit(f"No encuentro {owner}/{repo}, o la clave no tiene acceso a ese repositorio.")
    if not o.get("private"):
        raise SystemExit("Ese repositorio es público: hazlo privado antes de subir tus datos.")
    gh_guarda(cfg)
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
    <key>StandardOutPath</key><string>{carpeta / 'garmin-pulso-tarea.log'}</string>
    <key>StandardErrorPath</key><string>{carpeta / 'garmin-pulso-tarea.log'}</string>
  </dict>
</plist>
"""


def instalar(carpeta, horas):
    script = carpeta / "garmin_a_pulso.py"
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
            nombre = f"Pulso Garmin {h:02d}{m:02d}"
            tr = f'"{py}" "{script}" --diario --carpeta "{carpeta}"'
            r = subprocess.run(["schtasks", "/Create", "/F", "/SC", "DAILY", "/TN", nombre, "/ST", f"{h:02d}:{m:02d}", "/TR", tr], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"No se pudo programar la tarea: {(r.stderr or r.stdout).strip()}")
        return f"Programado cada día a las {texto_horas} con el Programador de tareas de Windows."
    if not shutil.which("crontab"):
        return ("No encuentro cron en este equipo. Programa a mano este comando cada día:\n"
                f'  "{py}" "{script}" --diario --carpeta "{carpeta}"')
    actual = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    lineas = [l for l in actual.splitlines() if "# pulso-garmin" not in l]
    for h, m in horas:
        lineas.append(f'{m} {h} * * * "{py}" "{script}" --diario --carpeta "{carpeta}" >> "{carpeta / "garmin-pulso-tarea.log"}" 2>&1 # pulso-garmin')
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
            if nombre.startswith("Pulso Garmin"):
                subprocess.run(["schtasks", "/Delete", "/F", "/TN", nombre], capture_output=True)
        return "Tarea quitada."
    if shutil.which("crontab"):
        actual = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        lineas = [l for l in actual.splitlines() if "# pulso-garmin" not in l]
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
    ap = argparse.ArgumentParser(description="Trae tus datos de Garmin Connect a Pulso.")
    ap.add_argument("dias", nargs="?", type=int, default=None, help="días hacia atrás (por defecto 60; 4 en modo diario)")
    ap.add_argument("--diario", action="store_true", help="modo automático: sin preguntas, últimos 4 días")
    ap.add_argument("--instalar", action="store_true", help="iniciar sesión, descargar 60 días y programarlo cada día")
    ap.add_argument("--desinstalar", action="store_true", help="quitar la tarea programada")
    ap.add_argument("--github", action="store_true", help="conectar tu repositorio privado de GitHub (para el móvil)")
    ap.add_argument("--carpeta", default=str(CARPETA), help="carpeta de Pulso (por defecto ~/Pulso)")
    ap.add_argument("--horas", default="07:30,21:30", help="horas de la tarea al instalar, p. ej. 07:30,21:30")
    a = ap.parse_args()
    carpeta = Path(a.carpeta).expanduser().resolve()

    if a.desinstalar:
        print(desinstalar())
        return
    carpeta.mkdir(parents=True, exist_ok=True)
    if a.github:
        configurar_github(carpeta)
        return
    dias = a.dias or (4 if a.diario else 60)

    if a.diario:
        try:
            g = conectar(interactivo=False)
            o, n = descargar(g, dias, carpeta, mostrar=False)
            anota(carpeta, f"OK: {n} días actualizados · {len(o['activities'])} actividades guardadas")
        except Exception as e:
            marca_error(carpeta, str(e))
            anota(carpeta, f"ERROR: {e}. Ejecuta el script a mano una vez para volver a iniciar sesión.")
            sube_y_anota(carpeta)
            sys.exit(1)
        sube_y_anota(carpeta)
        return

    g = conectar(interactivo=True)
    print(f"Descargando {dias} días de Garmin Connect en {carpeta}…")
    o, n = descargar(g, dias, carpeta)
    con_sueno = sum(1 for d in o["days"].values() if "sleepMin" in d)
    anota(carpeta, f"OK: {n} días con datos · {con_sueno} noches de sueño en total · {len(o['activities'])} actividades")
    sube_y_anota(carpeta)
    if a.instalar:
        print(instalar(carpeta, horas_de(a.horas)))
        print(f"\nÚltimo paso, en Pulso: Ajustes > Conexiones > Elegir carpeta > {carpeta}")
        if not gh_cfg():
            print("¿Usas Pulso también en el móvil? Ejecuta una vez:  python garmin_a_pulso.py --github")
    else:
        print(f"\nListo: {carpeta / ARCHIVO}. Si Pulso tiene conectada esa carpeta, lo importa solo;"
              " si no, arrastra el archivo a la app.")


if __name__ == "__main__":
    main()
