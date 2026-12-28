from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import json,time,threading,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rooms={}
lock=threading.Lock()
class H(SimpleHTTPRequestHandler):
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
   room=str(d['room'])[:20]; uid=str(d['id'])[:50]; now=time.time()
   with lock:
    r=rooms.setdefault(room,{'players':{},'items':[]})
    r['players']={k:v for k,v in r['players'].items() if now-v['time']<12}
    r['players'][uid]={'x':float(d['x']),'y':float(d['y']),'time':now}
    if 'item' in d and d['item'] not in r['items']: r['items'].append(d['item'])
    out=json.dumps({'players':r['players'],'items':r['items']}).encode()
   self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(out)
  except Exception: self.send_error(400)
ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT',8000))),H).serve_forever()
