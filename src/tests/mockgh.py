"""API de GitHub simulada (contents API) para las pruebas."""
import base64, hashlib, json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote
STORE = {}            # ruta -> bytes
STATE = {'private': True, 'fail_put': 0, 'puts': [], 'token': 'good'}
LOCK = threading.Lock()
def sha(b): return hashlib.sha1(b).hexdigest()
def dir_sha(prefix):
    return sha(''.join(f'{k}:{sha(v)}' for k, v in sorted(STORE.items()) if k.startswith(prefix)).encode())
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def cors(self):
        self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Access-Control-Allow-Headers', 'Authorization, Content-Type, Accept, X-GitHub-Api-Version')
        self.send_header('Access-Control-Allow-Methods', 'GET, PUT, OPTIONS'); self.send_header('Access-Control-Expose-Headers', 'ETag')
    def out(self, code, obj=None, raw=None):
        body = raw if raw is not None else json.dumps(obj).encode()
        self.send_response(code); self.cors(); self.send_header('Content-Type', 'application/json' if raw is None else 'application/octet-stream'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self.send_response(204); self.cors(); self.end_headers()
    def auth(self):
        if self.headers.get('Authorization') != 'Bearer ' + STATE['token']: self.out(401, {'message': 'Bad credentials'}); return False
        return True
    def parse(self):
        p = unquote(self.path.split('?')[0]).split('/')   # /repos/o/r/contents/...
        return '/'.join(p[5:]) if len(p) > 4 and p[4] == 'contents' else None, len(p) <= 4
    def do_GET(self):
        if not self.auth(): return
        path, is_repo = self.parse()
        with LOCK:
            if is_repo: return self.out(200, {'private': STATE['private'], 'full_name': 'u/pulso-datos'})
            path = path.strip('/')
            if path in STORE:
                b = STORE[path]
                if 'raw' in (self.headers.get('Accept') or ''): return self.out(200, raw=b)
                return self.out(200, {'name': path.split('/')[-1], 'path': path, 'sha': sha(b), 'size': len(b), 'type': 'file', 'encoding': 'base64', 'content': base64.encodebytes(b).decode()})
            pre = (path + '/') if path else ''
            kids = {}
            for k in STORE:
                if k.startswith(pre):
                    rest = k[len(pre):].split('/')
                    kids[rest[0]] = ('dir', dir_sha(pre + rest[0] + '/')) if len(rest) > 1 else ('file', sha(STORE[k]))
            if not STORE: return self.out(404, {'message': 'This repository is empty.'})
            if not kids: return self.out(404, {'message': 'Not Found'})
            return self.out(200, [{'name': n, 'path': pre + n, 'type': t, 'sha': s} for n, (t, s) in sorted(kids.items())])
    def do_PUT(self):
        if not self.auth(): return
        path, _ = self.parse(); path = path.strip('/')
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
        with LOCK:
            if STATE['fail_put'] > 0: STATE['fail_put'] -= 1; return self.out(409, {'message': 'is at X but expected Y'})
            if path in STORE:
                if not body.get('sha'): return self.out(422, {'message': '"sha" wasn\'t supplied.'})
                if body['sha'] != sha(STORE[path]): return self.out(409, {'message': 'does not match'})
            STORE[path] = base64.b64decode(body['content']); STATE['puts'].append((path, body.get('message')))
            return self.out(201 if not body.get('sha') else 200, {'content': {'sha': sha(STORE[path]), 'path': path}})
def start(port=8765):
    srv = ThreadingHTTPServer(('127.0.0.1', port), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv
if __name__ == '__main__':
    import time; start(); print('mock GitHub en 8765'); time.sleep(10**6)
