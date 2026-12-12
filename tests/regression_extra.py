import sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
DIR=sys.argv[1]; PORT=int(sys.argv[2])
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a,directory=DIR,**k)
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{PORT}/index.html'
def rec(n,ok,note=''): print(('PASS ' if ok else 'FAIL ')+n+('  | '+str(note) if note else ''))
FAIL_ALL="(()=>{if(!window.__o){window.__o=Storage.prototype.setItem}Storage.prototype.setItem=function(k,v){throw new DOMException('q','QuotaExceededError')}})()"
OK_SET="(()=>{if(window.__o)Storage.prototype.setItem=window.__o})()"
with sync_playwright() as p:
    b=p.chromium.launch()
    def fresh():
        c=b.new_context(viewport={'width':390,'height':844},service_workers='block'); pg=c.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(URL); pg.wait_for_timeout(500)
        pg.evaluate("localStorage.setItem('gt-v','74');document.getElementById('ob')&&document.getElementById('ob').remove()")
        return pg,errs,c
    def toasts(pg): return pg.evaluate("[...document.querySelectorAll('.toast')].map(x=>x.textContent)")
    # T15 what's new
    pg,errs,c=fresh()
    pg.evaluate("localStorage.setItem('gt-v','72');whatsNew()"); pg.wait_for_timeout(200)
    rec('T15 release notes show once and mark v74', pg.evaluate("localStorage.getItem('gt-v')")=='74' and 'Body fat, a better resting rate' in pg.evaluate("$('#sh').textContent"))
    pg.evaluate("closeSheet()"); pg.wait_for_timeout(500); pg.evaluate("whatsNew()"); pg.wait_for_timeout(100)
    rec('T15b not shown twice', pg.evaluate("$('#sh').textContent")=='' )
    c.close()
    # T17 removeItem broken -> overwritten with 'null', not restored
    pg,errs,c=fresh()
    pg.evaluate("A.tmStart()");pg.wait_for_timeout(200);pg.evaluate("A.tmGo('0')");pg.evaluate("TS.t0=Date.now()-90000;A.tmFinish()");pg.wait_for_timeout(150)
    pg.evaluate("()=>{window.__r=Storage.prototype.removeItem;Storage.prototype.removeItem=function(){throw new Error('x')}}")
    pg.evaluate("A.tmDrop()");pg.wait_for_timeout(150)
    pg.evaluate("document.querySelector('#sh button[data-a=ask]').click()");pg.wait_for_timeout(150)
    pg.evaluate("()=>{Storage.prototype.removeItem=window.__r}")
    pg.evaluate("A.tmStart()");pg.wait_for_timeout(200)
    rec('T17 discard sticks even if the key cannot be removed',pg.evaluate("TS&&TS.st")=='setup',pg.evaluate("localStorage.getItem('gt-t')"))
    c.close()
    # T18 completed session cannot be saved twice via stale recovery
    pg,errs,c=fresh()
    pg.evaluate("A.tmStart()");pg.wait_for_timeout(200);pg.evaluate("A.tmGo('0')");pg.evaluate("TS.t0=Date.now()-90000;A.tmFinish()");pg.wait_for_timeout(150)
    saved=pg.evaluate("localStorage.getItem('gt-t')")
    pg.evaluate("A.tmSave()");pg.wait_for_timeout(200);pg.evaluate("tmClose()")
    pg.evaluate("(s)=>localStorage.setItem('gt-t',s)",saved)   # stale recovery came back
    pg.evaluate("A.tmStart()");pg.wait_for_timeout(250)
    rec('T18 stale recovery of an already saved session is ignored',pg.evaluate("TS&&TS.st")=='setup' and pg.evaluate("S.tm.length")==1,pg.evaluate("TS&&TS.st"))
    c.close()
    # T19 recovery write failure message
    pg,errs,c=fresh()
    pg.evaluate("A.tmStart()");pg.wait_for_timeout(200);pg.evaluate("A.tmGo('0')")
    pg.evaluate(FAIL_ALL);pg.evaluate("tmTick()");pg.wait_for_timeout(200)
    tt=toasts(pg); pg.evaluate(OK_SET)
    rec('T19 recovery write failure is reported clearly',any('recovery' in x for x in tt),tt)
    c.close()
    # T20 expiry notices
    pg,errs,c=fresh()
    pg.evaluate("localStorage.setItem('gt-t',JSON.stringify({segs:[[1,5,0,0]],v:5,g:0,r:0,t0:null,acc:0,paused:true,started:Date.now()-7*3600e3}))")
    pg.evaluate("loadTS()");pg.wait_for_timeout(200)
    tt=toasts(pg)
    rec('T20 expired treadmill session says so',any('too old' in x for x in tt),tt)
    # future timestamp rejected
    pg.evaluate("localStorage.setItem('gt-t',JSON.stringify({segs:[[1,5,0,0]],v:5,g:0,r:0,t0:Date.now()+36e5,acc:0,paused:false,started:Date.now()+36e5}))")
    rec('T20b future-dated recovery is rejected',pg.evaluate("loadTS()")==False)
    c.close()
    # T21 storage never works at all: app still usable, honest
    pg,errs,c=fresh()
    pg.evaluate(FAIL_ALL);pg.evaluate("A.pro('10')");pg.wait_for_timeout(150)
    tt=toasts(pg); v=pg.evaluate("(S.pro||{})[td()]||0"); pg.evaluate(OK_SET)
    rec('T21 unwritable storage: change undone and user told',v==0 and any('undone' in x for x in tt),tt)
    rec('T21b no page errors',not errs,errs[:2]); c.close()
    # T22 visual: cardio list + settings row
    pg,errs,c=fresh()
    pg.evaluate("S.tm=Array.from({length:15},(_,i)=>({d:ymd(new Date(Date.now()-(20-i)*864e5)),day:0,seg:[[10,5,0,0]],ef:1,af:0}));sv()")
    pg.evaluate("tab='p';ptab='tm'")
    names=pg.evaluate("typeof PTABS!=='undefined'?JSON.stringify(PTABS):'none'")
    print('ptabs',names[:200])
    c.close(); b.close()
