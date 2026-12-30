import threading,secrets,webbrowser,socket,sys,traceback
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from contextlib import closing
from core import *
import ebay
lock=threading.RLock()
key=secrets.token_urlsafe(24)
phone='--phone' in sys.argv
issues=[]
syncnote='Not connected'
jobs={}
def worker(s,action):
    try:
        with closing(connect()) as db:
            with lock: m=meta(db,s)
            old=m.copy()
            (studio if action=='studio' else draft)(s,m)
            with lock:
                current=meta(db,s)
                for k,v in m.items():
                    if current.get(k)==old.get(k): current[k]=v
                save(db,s,current)
                jobs[s]='Review results'
    except Exception as e: jobs[s]='Failed: '+str(e)
def background():
    global issues,syncnote
    last=0
    while True:
        try:
            with closing(connect()) as db,lock:
                issues=scan(db)
                if os.getenv('RACK_AI')=='YES':
                    for (s,) in db.execute('SELECT sku FROM info').fetchall():
                        m=meta(db,s)
                        if not m['description'] and not m.get('legacy') and s not in jobs and 'Running' not in jobs.values():
                            jobs[s]='Running'
                            threading.Thread(target=worker,args=(s,'draft'),daemon=True).start()
                            break
                if ebay.enabled() and time.time()-last>600:
                    last=time.time()
                    try:
                        ebay.sync(db)
                        syncnote='Checked '+time.strftime('%H:%M')
                    except Exception as e: syncnote='Sync failed: '+str(e)
        except Exception as e: issues=[str(e)]
        time.sleep(6)
def action(db,d,local):
    a=d['action']
    s=d.get('sku','')
    if a=='upload':
        return ingest(db,d['price'],[base64.b64decode(x,validate=True) for x in d['pics']] if len(d['pics'])==3 else [],d.get('title',''))
    if a=='import': return migrate(db)
    m=meta(db,s)
    if a=='save':
        m.update({k:str(v).strip() for k,v in d['fields'].items() if k in 'title description brand size category condition weight color catid aspects urls'.split()})
        save(db,s,m)
    elif a in ('draft','studio'):
        if jobs.get(s)=='Running': raise ValueError('Still processing')
        jobs[s]='Running'
        threading.Thread(target=worker,args=(s,a),daemon=True).start()
    elif a=='original':
        m['studio']=False
        save(db,s,m)
    elif a=='publish' and local: ebay.publish(db,s)
    elif a=='sync' and local: ebay.sync(db)
    elif a in ('live','sold','closed','begin','absent'):
        tracker.run(db,a,s,d['site'],*([d['value']] if a in ('live','sold') else []))
    else: raise ValueError('Action unavailable')
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def reply(self,body,kind='application/json',status=200):
        if kind=='application/json': body=json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def handle_req(self):
        host=self.headers.get('Host','')
        if host not in hosts: return self.reply('Unknown host',status=403)
        local=self.client_address[0]=='127.0.0.1'
        if self.path=='/' and self.command=='GET':
            page=Path(__file__).with_name('index.html').read_text(encoding='utf8')
            return self.reply(page.replace('KEYHERE',key if local else '').encode(),'text/html; charset=utf-8')
        if not secrets.compare_digest(self.headers.get('X-Key',''),key): return self.reply('Open the current link from the PC',status=403)
        try:
            with lock,closing(connect()) as db:
                if self.command=='POST':
                    if self.headers.get('Origin')!='http://'+host: raise ValueError('Invalid origin')
                    n=int(self.headers.get('Content-Length','0'))
                    if not 0<n<90000000: raise ValueError('Upload under 65 MB total')
                    return self.reply(action(db,json.loads(self.rfile.read(n)),local))
                if self.path=='/state':
                    return self.reply(dict(rows=tracker.run(db,'status'),info={s:json.loads(m) for s,m in db.execute('SELECT * FROM info')},issues=issues,jobs=jobs,local=local,ebay=ebay.enabled(),sync=syncnote))
                _,what,s,i=self.path.split('/')
                m=meta(db,s)
                if what=='pack': return self.reply(pack(db,s),'application/zip')
                if what=='photo': return self.reply(photos(s,m)[int(i)].read_bytes(),'image/jpeg')
                raise ValueError('Bad route')
        except Exception as e: self.reply(str(e),status=400)
    do_GET=do_POST=handle_req
hosts={'127.0.0.1:8765'}
if __name__=='__main__':
    server=ThreadingHTTPServer(('0.0.0.0' if phone else '127.0.0.1',8765),Handler)
    if phone:
        ip=socket.gethostbyname(socket.gethostname())
        hosts.add(ip+':8765')
        print('Private Wi-Fi only. Phone link: http://'+ip+':8765/#'+key,flush=True)
    threading.Thread(target=background,daemon=True).start()
    print('Rack running at http://127.0.0.1:8765/',flush=True)
    if '--quiet' not in sys.argv: webbrowser.open('http://127.0.0.1:8765/')
    server.serve_forever()
