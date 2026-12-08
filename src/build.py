import base64, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
FONTS = ROOT / 'fonts'

def slug(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

ALCOHOL = ('cerveza|', 'vino ', 'destilado')

def parse_foods():
    foods, ids, warns = [], set(), []
    for ln, line in enumerate((ROOT / 'foods.txt').read_text('utf-8').splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        parts = line.split('|')
        if len(parts) != 12:
            sys.exit(f'línea {ln}: {len(parts)} campos')
        cat, n, v = parts[0], parts[1].strip(), parts[2].strip()
        kcal, p, c, sug, fat, sat, fib, salt = [float(x) for x in parts[3:11]]
        u = []
        if parts[11].strip():
            for seg in parts[11].split(';'):
                lab, g = seg.rsplit(':', 1)
                u.append([lab.strip(), float(g)])
        fid = slug(n) + ('__' + slug(v) if v else '')
        if fid in ids:
            sys.exit(f'id duplicado {fid}')
        ids.add(fid)
        # comprobaciones de coherencia
        calc = 4 * p + 4 * c + 9 * fat + 2 * fib
        key = (n + '|' + v).lower()
        if not any(a in key for a in ALCOHOL):
            if abs(calc - kcal) > max(12, 0.08 * kcal):
                warns.append(f'{fid}: kcal {kcal} vs calc {calc:.0f}')
        if sug > c + 0.01: warns.append(f'{fid}: azúcar > HC')
        if sat > fat + 0.01: warns.append(f'{fid}: sat > grasa')
        if p + c + fat + fib > 100.5: warns.append(f'{fid}: suma > 100 g')
        f = {'id': fid, 'cat': cat, 'n': n, 'v': v, 'kcal': kcal, 'p': p, 'c': c, 'sug': sug,
             'fat': fat, 'sat': sat, 'fib': fib, 'salt': salt}
        if u: f['u'] = u
        foods.append(f)
    return foods, warns

STORES = ('mercadona', 'eroski', 'carrefour')

def parse_super(ids):
    foods, warns = [], []
    for ln, line in enumerate((ROOT / 'foods_super.txt').read_text('utf-8').splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        parts = line.split('|')
        if len(parts) != 15:
            sys.exit(f'super línea {ln}: {len(parts)} campos')
        st, cat, n, v, b = [x.strip() for x in parts[:5]]
        assert st in STORES, st
        num = lambda x: float(x) if x.strip() != '' else None
        kcal, p, c, sug, fat, sat, fib, salt = [num(x) for x in parts[5:13]]
        u = []
        if parts[13].strip():
            for seg in parts[13].split(';'):
                lab, g = seg.rsplit(':', 1)
                u.append([lab.strip(), float(g)])
        src = parts[14].strip()
        fid = slug(st) + '--' + slug(n) + ('__' + slug(v) if v else '')
        if fid in ids:
            sys.exit(f'id duplicado {fid}')
        ids.add(fid)
        calc = 4 * p + 4 * c + 9 * fat + 2 * (fib or 0)
        if fib is None:
            ok = -max(12, 0.06 * kcal) <= kcal - calc <= max(25, 0.12 * kcal)
        else:
            ok = abs(calc - kcal) <= max(12, 0.08 * kcal)
        if not ok:
            warns.append(f'DESCARTADO {fid}: kcal {kcal} vs calc {calc:.0f}')
            continue
        if sug is not None and sug > c + 0.01: warns.append(f'{fid}: azúcar > HC')
        if sat is not None and sat > fat + 0.01: warns.append(f'{fid}: sat > grasa')
        f = {'id': fid, 'cat': cat, 'n': n, 'v': v, 'kcal': kcal, 'p': p, 'c': c, 'sug': sug, 'fat': fat, 'sat': sat, 'fib': fib, 'salt': salt,
             'st': st, 'b': b, 'src': src}
        if u: f['u'] = u
        foods.append(f)
    return foods, warns

def font_face(family, file, weight):
    b64 = base64.b64encode(file.read_bytes()).decode()
    return (f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{b64}) format('woff2');"
            f"font-weight:{weight};font-style:normal;font-display:swap}}")

def main():
    foods, warns = parse_foods()
    print(f'{len(foods)} alimentos genéricos')
    sup, w2 = parse_super(set(f['id'] for f in foods))
    from collections import Counter
    print(f'{len(sup)} de supermercado', dict(Counter(f['st'] for f in sup)))
    warns += w2
    foods += sup
    # micronutrientes (potasio, calcio, hierro, magnesio, vitamina D, vitamina C) de la base genérica
    byid = {f['id']: f for f in foods}; nmi = 0
    for ln, line in enumerate((ROOT / 'foods_micro.txt').read_text('utf-8').splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        parts = line.split('|')
        if len(parts) != 7:
            sys.exit(f'micro línea {ln}: {len(parts)} campos')
        if parts[0] not in byid:
            warns.append(f'micro: id desconocido {parts[0]}'); continue
        byid[parts[0]]['mi'] = [float(x) for x in parts[1:]]; nmi += 1
    print(f'{nmi} alimentos con micronutrientes')
    for w in warns: print('  AVISO', w)
    css_fonts = '\n'.join([
        font_face('Oswald', FONTS / 'oswald-latin-wght-normal.woff2', '200 700'),
        font_face('IBM Plex Sans', FONTS / 'ibm-plex-sans-latin-400-normal.woff2', '400'),
        font_face('IBM Plex Sans', FONTS / 'ibm-plex-sans-latin-500-normal.woff2', '500'),
        font_face('IBM Plex Sans', FONTS / 'ibm-plex-sans-latin-600-normal.woff2', '600'),
    ])
    tpl = (ROOT / 'app.html').read_text('utf-8')
    out = tpl.replace('/*__FONTS__*/', css_fonts).replace('/*__FOODS__*/[]', json.dumps(foods, ensure_ascii=False, separators=(',', ':')))
    out = out.replace("/*__GARMIN__*/''", json.dumps((ROOT / 'garmin_a_pulso.py').read_text('utf-8'), ensure_ascii=False).replace('</', '<\\/'))
    out = out.replace("/*__COROS__*/''", json.dumps((ROOT / 'coros_a_pulso.py').read_text('utf-8'), ensure_ascii=False).replace('</', '<\\/'))
    assert '__FONTS__' not in out and '__FOODS__' not in out and '__GARMIN__' not in out and '__COROS__' not in out
    dist = ROOT / 'dist'; dist.mkdir(exist_ok=True)
    (dist / 'Pulso Tracker.html').write_text(out, 'utf-8')
    print('OK', round(len(out.encode()) / 1024), 'KB')

if __name__ == '__main__':
    main()
