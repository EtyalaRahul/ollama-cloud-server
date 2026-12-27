import os, subprocess, time, threading, hmac, http.client, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEY = os.environ.get('API_KEY', '')
if not KEY:
    raise SystemExit('Set API_KEY before starting the container')
MODEL = os.getenv('MODEL', 'gpt-oss:20b')
ready = threading.Event()

def initialize():
    for _ in range(120):
        try:
            c = http.client.HTTPConnection('127.0.0.1', 11434, timeout=2)
            c.request('GET', '/api/tags')
            r = c.getresponse(); r.read(); c.close()
            if r.status == 200: break
        except OSError: pass
        time.sleep(1)
    else:
        print('Ollama did not start'); return
    if subprocess.call(['ollama', 'pull', MODEL]) == 0:
        ready.set()
    else:
        print('Model pull failed; check logs and restart')

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, obj):
        body = json.dumps(obj).encode()
        self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self): self.proxy()
    def do_POST(self): self.proxy()
    def proxy(self):
        if self.path == '/health':
            return self.reply(200 if ready.is_set() else 503, {'ready':ready.is_set()})
        if not hmac.compare_digest(self.headers.get('Authorization','').encode(), ('Bearer '+KEY).encode()):
            return self.reply(401, {'error':'Unauthorized'})
        if not ready.is_set(): return self.reply(503, {'error':'Model initializing'})
        allowed = {'/api/chat','/api/generate','/api/tags','/api/embed','/v1/chat/completions','/v1/models','/v1/embeddings'}
        if self.path not in allowed: return self.reply(404, {'error':'Not found'})
        try: n = int(self.headers.get('Content-Length','0'))
        except ValueError: return self.reply(400, {'error':'Invalid length'})
        if n < 0 or n > 8*1024*1024: return self.reply(413, {'error':'Invalid body size'})
        body = self.rfile.read(n) if n else None
        c = http.client.HTTPConnection('127.0.0.1',11434,timeout=600)
        try:
            c.request(self.command,self.path,body,{'Content-Type':'application/json'})
            r = c.getresponse()
        except OSError:
            c.close(); return self.reply(502, {'error':'Ollama unavailable'})
        try:
            self.send_response(r.status); self.send_header('Content-Type',r.getheader('Content-Type','application/json')); self.send_header('Connection','close'); self.end_headers()
            self.close_connection = True
            while True:
                chunk = r.read1(8192)
                if not chunk: break
                self.wfile.write(chunk); self.wfile.flush()
        except OSError: pass
        finally: c.close()

if __name__ == '__main__':
    proc = subprocess.Popen(['ollama','serve'])
    threading.Thread(target=initialize,daemon=True).start()
    try: ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler).serve_forever()
    finally: proc.terminate()
