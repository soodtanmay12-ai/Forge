"""Forge v75 checks: add/remove a set during a session and the 'Why N sets?' panel.
Run:  python3 -I tests/v75_sets.py [port]"""
import sys, os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8731
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=DIR, **k)
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
res = []
def rec(n, ok, note=''):
    res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + ('  | ' + str(note) if note else ''))
def launch(p):
    exe = '/usr/bin/google-chrome'
    return p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if os.path.exists(exe) else p.chromium.launch()
with sync_playwright() as p:
    b = launch(p)
    c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block'); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(500)
    pg.evaluate("localStorage.setItem('gt-v','74');document.getElementById('ob')&&document.getElementById('ob').remove()")
    pg.evaluate("begin(2,'full',0,true)"); pg.wait_for_timeout(300)   # Wednesday: leg press 4, leg extension 3
    ev = lambda js: pg.evaluate(js)
    rec('session open with a sets row', ev("!!document.querySelector('.setc')") and ev("!!document.querySelector('.setc [data-a=setwhy]')"))
    n0 = ev("SS.items[SS.i].n"); tot0 = ev("setsTot(SS)")
    pg.click('button[data-a=setp]'); pg.wait_for_timeout(250)
    rec('+ adds a set: planned, dots and total go up', ev("SS.items[SS.i].n") == n0 + 1 and ev("document.querySelectorAll('.tg .dots i').length") == n0 + 1 and ev("setsTot(SS)") == tot0 + 1, (n0, ev("SS.items[SS.i].n")))
    rec('row says was N', 'was ' + str(n0) in ev("document.querySelector('.setc .mu').textContent"), ev("document.querySelector('.setc .mu').textContent"))
    pg.click('button[data-a=setm]'); pg.wait_for_timeout(250)
    rec('- removes it again', ev("SS.items[SS.i].n") == n0)
    # cannot go below logged sets
    ev("()=>{if(SS.loadMissing){SS.w=20;SS.loadMissing=0}logSet()}"); pg.wait_for_timeout(200)
    for _ in range(n0 + 2):
        if ev("SS.i") != 0: break
        ev("A.setm()")
    rec('cannot remove below logged sets (1 logged)', ev("SS.items[0].n") >= 1 and ev("SS.items[0].n") >= ev("(SS.sets[SS.items[0].id]||[]).length"), ev("SS.items[0].n"))
    # cap
    ev("SS.i=0;sess()")
    for _ in range(15): ev("A.setp()")
    rec('cap at 10 sets', ev("SS.items[0].n") == 10, ev("SS.items[0].n"))
    ev("while(SS.items[0].n>4)A.setm()")
    # persistence and resume
    saved = ev("JSON.parse(localStorage.getItem('gt-s'))")
    rec('saved session keeps the new count and passes validation', saved and saved['items'][0]['n'] == 4 and ev("validSessionV14(JSON.parse(localStorage.getItem('gt-s')))"), saved and saved['items'][0])
    # why sheet
    ev("()=>{SS.i=SS.items.findIndex(x=>!PI.has(x.id));SS.items[SS.i].n=3;SS.items[SS.i].p0=3;sess()}"); pg.wait_for_timeout(200)
    ev("A.setp()")
    pg.click('button[data-a=setwhy]'); pg.wait_for_timeout(250)
    h = ev("document.querySelector('#sh').innerText")
    rec('why sheet renders with title, weekly arithmetic and the band', 'Why 4 sets?' in h and 'effective sets a week' in h and 'starting band' in h, h[:200].replace('\n', ' '))
    rec('why sheet notes the change', 'You changed' in h, h[-300:].replace('\n',' '))
    rec('why sheet has no NaN/undefined', not any(w in h for w in ['NaN', 'undefined', 'null']))
    ev("closeSheet()")
    # extra, swapped and posture exercises all explain themselves
    allok = ev("()=>{const out=[];for(let i=0;i<SS.items.length;i++){SS.i=i;const o=whySets75();const t=JSON.stringify(o);if(/NaN|undefined/.test(t)||!o.why.length)out.push(SS.items[i].id)}return out}")
    rec('every exercise of every day explains its sets', allok == [], allok)
    days = ev("()=>{const bad=[];for(let d=0;d<7;d++){const l=items(d,'full',0,true);SS={di:d,items:l,i:0,sets:{},pr:new Set(),t:Date.now(),mode:'full',minutes:0,pw:0,key:1};for(let i=0;i<l.length;i++){SS.i=i;const t=JSON.stringify(whySets75());if(/NaN|undefined/.test(t))bad.push(d+':'+l[i].id)}}SS=null;return bad}")
    rec('all days: no NaN or undefined in explanations', days == [], days)
    # fully logging an exercise with an added set, then finishing: still counts as a full session
    pg.evaluate("begin(0,'full',0,true)"); pg.wait_for_timeout(250)
    ev("A.setp()")  # first exercise: one extra set
    ev("()=>{let g=0;while(SS&&g++<120){const it=SS.items[SS.i];if(!it)break;if(SS.loadMissing){SS.w=20;SS.loadMissing=0}if((SS.sets[it.id]||[]).length>=it.n){const o=open72(SS.i);if(!o.length)break;SS.i=o[0];setup();continue}logSet();if(!SS)break}}")
    pg.wait_for_timeout(300)
    last = ev("S.log[S.log.length-1]&&S.log[S.log.length-1].mode")
    rec('all planned sets plus one extra: session saved as full', last == 'full', last)
    # removing a set then finishing everything: counts as short
    pg.evaluate("begin(0,'full',0,true)"); pg.wait_for_timeout(250)
    ev("A.setm()")
    ev("()=>{let g=0;while(SS&&g++<120){const it=SS.items[SS.i];if(!it)break;if(SS.loadMissing){SS.w=20;SS.loadMissing=0}if((SS.sets[it.id]||[]).length>=it.n){const o=open72(SS.i);if(!o.length){fin();break}SS.i=o[0];setup();continue}logSet();if(!SS)break}}")
    pg.wait_for_timeout(300)
    last = ev("S.log[S.log.length-1]&&S.log[S.log.length-1].mode")
    rec('a removed set makes it a short (mini) session', last == 'mini', last)
    # change exercise after adding a set keeps the total
    pg.evaluate("begin(2,'full',0,true)"); pg.wait_for_timeout(250)
    ev("A.setp()"); t1 = ev("setsTot(SS)")
    ev("()=>{if(SS.loadMissing){SS.w=20;SS.loadMissing=0}logSet()}"); pg.wait_for_timeout(150)
    cand = ev("()=>{const l=mswList();return (l.same[0]||l.other[0])||null}")
    if cand:
        ev(f"A.mswp('{cand}')"); pg.wait_for_timeout(200)
        rec('swap after adding keeps the total number of sets', ev("setsTot(SS)") == t1, (t1, ev("setsTot(SS)")))
    else:
        rec('swap candidate available', False)
    # dark mode screenshot-free render check
    c2 = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', color_scheme='dark'); pg2 = c2.new_page(); e2 = []
    pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.goto(f'http://127.0.0.1:{PORT}/index.html'); pg2.wait_for_timeout(400)
    pg2.evaluate("localStorage.setItem('gt-v','74');document.getElementById('ob')&&document.getElementById('ob').remove();begin(0,'full',0,true)"); pg2.wait_for_timeout(300)
    pg2.screenshot(path='/tmp/v75_dark.png')
    rec('dark mode session renders, no page errors', not e2, e2[:2])
    rec('no page errors in light flow', not errs, errs[:3])
    c.close(); c2.close(); b.close()
print(f'SUMMARY {sum(res)} passed, {len(res) - sum(res)} failed')
sys.exit(0 if all(res) else 1)
