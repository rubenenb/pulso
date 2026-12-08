# Genera archivos .FIT sintéticos para probar el lector
import struct, sys, time, zipfile, io
EPOCH = 631065600
def fit(sport, secs, power=None, speed=None, hr=None, start_unix=None):
    start = int((start_unix or time.time() - 86400 * 2)) - EPOCH
    out = bytearray()
    def defn(lt, g, fields):
        out.extend(bytes([0x40 | lt, 0, 0]) + struct.pack('<H', g) + bytes([len(fields)]))
        for num, size, bt in fields: out.extend(bytes([num, size, bt]))
    rec = [(253, 4, 0x86), (3, 1, 0x02), (7, 2, 0x84), (73, 4, 0x86), (5, 4, 0x86)]
    defn(0, 20, rec)
    dist = 0.0
    for t in range(secs):
        v = speed(t); dist += v
        out.extend(bytes([0]) + struct.pack('<IBHII', start + t, int(hr(t)), int(power(t)) if power else 0xFFFF, int(v * 1000), int(dist * 100)))
    defn(1, 18, [(2, 4, 0x86), (5, 1, 0x00), (8, 4, 0x86), (9, 4, 0x86), (16, 1, 0x02), (20, 2, 0x84)])
    avgp = int(sum(power(t) for t in range(secs)) / secs) if power else 0xFFFF
    out.extend(bytes([1]) + struct.pack('<IBIIBH', start, sport, secs * 1000, int(dist * 100), int(sum(hr(t) for t in range(secs)) / secs), avgp))
    defn(2, 34, [(253, 4, 0x86), (5, 4, 0x86)])
    out.extend(bytes([2]) + struct.pack('<II', start + secs, start + secs + 3600))
    hdr = struct.pack('<BBHI', 14, 0x10, 2100, len(out)) + b'.FIT' + b'\x00\x00'
    return hdr + bytes(out) + b'\x00\x00'
bike = fit(2, 3600, power=lambda t: 150 if t < 600 else 262 if t < 1800 else 205, speed=lambda t: 9.0, hr=lambda t: 120 + min(40, t / 60), start_unix=time.time() - 86400 * 3)
run = fit(1, 3600, speed=lambda t: 3.0 if t > 300 else 2.6, hr=lambda t: 140 + 12 * t / 3600, start_unix=time.time() - 86400 * 1)
open('testfit/bici.fit', 'wb').write(bike); open('testfit/carrera.fit', 'wb').write(run)
z = io.BytesIO()
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf: zf.writestr('WorkoutFiles/2026-12-05-run.fit', run); zf.writestr('WorkoutFiles/2026-12-05-bike.fit', bike)
open('testfit/WorkoutFileExport.zip', 'wb').write(z.getvalue())
print('ok', len(bike), len(run))
