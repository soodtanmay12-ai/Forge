"""Forge v76 checks: food engine, custom meals, session editor, swipeable bar.
Run:  python3 -I tests/v76_food.py [port]"""
import sys, os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8741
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
    ev = lambda js: pg.evaluate(js)
    # data integrity
    rec('every recipe ingredient exists in the food table', ev("RC76.every(r=>r.it.every(i=>FD76[i[0]]))"))
    rec('food table has no NaN', ev("FDL76.every(x=>[x.p,x.ch,x.f].every(Number.isFinite)&&x.p+x.ch+x.f<=100.5)"), ev("FDL76.filter(x=>x.p+x.ch+x.f>100.5).map(x=>x.id)"))
    rows = ev("RC76.map(r=>{const m=rm76(r,1),s=100/r.fw;return [r.n,Math.round(m.p*s*10)/10,Math.round(m.c*s*10)/10,Math.round(m.f*s*10)/10,k76(m.p*s,m.c*s,m.f*s)]})")
    bad = [r for r in rows if not (15 <= r[4] <= 400)]
    rec('every dish is 15 to 400 kcal per 100 g cooked', not bad, bad)
    for r in rows: print('   ', r)
    rec('restaurant richness adds fat', ev("rm76(RC76[0],1.7).f>rm76(RC76[0],1).f"))
    rec('cooked chicken breast about 31 g protein per 100 g', abs(ev("fm76('chickb',100,'c').p")-31.25)<1)
    # Fuel card
    ev("tab='f';render()"); pg.wait_for_timeout(200)
    rec('Fuel shows the log card and macros', ev("!!document.querySelector('#fl76 .mac76')"))
    p0 = ev("S.pro[td()]||0")
    ev("FSM76='log';A.fpk76('r:r0')"); pg.wait_for_timeout(150)
    rec('dish sheet opens with a range', 'likely' in ev("document.getElementById('q76m').textContent"), ev("document.getElementById('q76m').textContent"))
    pg.click('button[data-a=q76add]'); pg.wait_for_timeout(300)
    p1 = ev("S.pro[td()]||0"); k1 = ev("S.pk[td()]||0")
    rec('logging a dal raises protein and kcal', p1 > p0 and k1 > 0, (p0, p1, k1))
    rec('entry shows in Logged today', ev("document.querySelectorAll('#fl76 .fr').length")==1)
    m = ev("dm76(td())"); rec('macros P/C/F present', m['p']>0 and m['c']>0 and m['f']>0, m)
    ev("A.pf('eg:1')"); pg.wait_for_timeout(100)
    rec('old counters still add on top of the log', ev("S.pro[td()]")>p1)
    ev("A.fdel76('0')"); pg.wait_for_timeout(100)
    rec('removing the entry removes its macros', ev("flA76(td()).length")==0 and ev("S.pro[td()]")<p1+7)
    # custom meal
    ev("A.cm76()"); ev("bAdd76('f:rice')"); ev("bAdd76('f:toor')"); ev("bAdd76('f:ghee')")
    ev("B76.n='Test khichdi';B76.it[0][2]=60;B76.it[1][2]=30;B76.it[2][2]=5;B76.fw=480;B76.dg=240;bs76()")
    pg.wait_for_timeout(150)
    rec('builder shows per-serving numbers', 'Per 240 g' in ev("document.querySelector('#sh').textContent"))
    ev("A.bsave76()"); pg.wait_for_timeout(300)
    rec('meal saved', ev("fmeals76().length")==1)
    ev("location.reload()"); pg.wait_for_timeout(600)
    pg.evaluate("document.getElementById('ob')&&document.getElementById('ob').remove()")
    rec('meal survives a reload', ev("fmeals76().length")==1 and ev("fmeals76()[0].n")=='Test khichdi')
    ev("A.mq76(fmeals76()[0].id)"); pg.wait_for_timeout(150)
    rec('saved meal logs with default serving', ev("Q76.g")==240)
    ev("A.q76add()"); pg.wait_for_timeout(200)
    rec('saved meal added to today', ev("flA76(td()).some(e=>e.n==='Test khichdi')"))
    bk = ev("(()=>{const o=JSON.parse(JSON.stringify(S));return validBackupV10(o)})()")
    rec('backup with food log and meals validates', bk)
    # session editor
    ev("""(()=>{const ids=Object.keys(E).filter(i=>!PI.has(i));S.log.push({d:td(),day:S.cur,mode:'full',ex:{[ids[0]]:[[40,10,2],[40,9,2]],[ids[1]]:[[20,12,2]]}});sv();tab='t';render()})()""")
    pg.wait_for_timeout(300)
    txt = ev("document.getElementById('cta').textContent")
    rec('bar says Session complete with Edit session and no Train again', 'Session complete' in txt and 'Edit session' in txt and 'Train again' not in txt, txt)
    rec('Train again is gone from the screen', 'Train again' not in ev("document.body.innerText"))
    ev("A.esess76()"); pg.wait_for_timeout(150)
    n0 = ev("document.querySelectorAll('.es76s').length")
    ev("A.esd76('"+str(ev("S.log.length-1"))+":'+Object.keys(S.log[S.log.length-1].ex)[0]+':0')"); pg.wait_for_timeout(200)
    rec('deleting a set removes it', ev("document.querySelectorAll('.es76s').length")==n0-1, (n0, ev("document.querySelectorAll('.es76s').length")))
    li = ev("S.log.length-1")
    ev("A.esq76('"+str(li)+":'+Object.keys(E).filter(i=>!PI.has(i))[5])" if False else "A.esp76(S.log.length-1+':'+Object.keys(E).filter(i=>!PI.has(i))[5])"); pg.wait_for_timeout(150)
    pg.fill('#es76w','30'); pg.fill('#es76r','8'); pg.fill('#es76n','2')
    pg.click('button[data-a=esq76]'); pg.wait_for_timeout(300)
    rec('adding an exercise log with 2 sets', ev("Object.keys(S.log[S.log.length-1].ex).length")==3 and ev("document.querySelectorAll('.es76s').length")==n0-1+2)
    rec('backup still valid after edits', ev("validBackupV10(JSON.parse(JSON.stringify(S)))"))
    ev("closeSheet()"); pg.wait_for_timeout(300)
    # swipe to dismiss
    box = pg.locator('#cta').bounding_box()
    pg.mouse.move(box['x']+60, box['y']+box['height']/2); pg.mouse.down(); pg.mouse.move(box['x']+150, box['y']+box['height']/2, steps=6); pg.mouse.move(box['x']+260, box['y']+box['height']/2, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
    rec('swiping the bar removes it', not ev("document.getElementById('cta').classList.contains('on')"))
    ev("render(false)"); pg.wait_for_timeout(200)
    rec('it stays gone after a re-render', not ev("document.getElementById('cta').classList.contains('on')"))
    pg.screenshot(path='/tmp/v76_today.png')
    ev("tab='t';render()");pg.wait_for_timeout(200)
    rec('Today keeps an Edit today’s session row after the bar is swiped away', ev("!!document.querySelector('#m [data-a=esess76], main [data-a=esess76], .crd[data-a=esess76]')"))
    pg.click('.crd[data-a=esess76]'); pg.wait_for_timeout(200)
    rec('that row opens the editor', 'Today’s session' in ev("document.getElementById('sh').textContent"))
    rec('no page errors', not errs, errs[:3])
    b.close()
print(f"{sum(res)} of {len(res)} passed"); sys.exit(0 if all(res) else 1)
