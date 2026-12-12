import sys, json, threading, http.server, socketserver, functools, time
from playwright.sync_api import sync_playwright

DIR = sys.argv[1]
PORT = int(sys.argv[2])
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=DIR, **k)
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), Q)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{PORT}/index.html'

res = {}
def rec(name, ok, note=''):
    res[name] = (ok, note)
    print(('PASS ' if ok else 'FAIL ') + name + ('  | ' + str(note) if note else ''))

FAIL_GT = "(()=>{if(!window.__o){window.__o=Storage.prototype.setItem}Storage.prototype.setItem=function(k,v){if(k==='gt')throw new DOMException('q','QuotaExceededError');return window.__o.call(this,k,v)}})()"
FAIL_ALL = "(()=>{if(!window.__o){window.__o=Storage.prototype.setItem}Storage.prototype.setItem=function(k,v){throw new DOMException('q','QuotaExceededError')}})()"
OK_SET = "(()=>{if(window.__o)Storage.prototype.setItem=window.__o})()"

with sync_playwright() as p:
    b = p.chromium.launch()
    def fresh(seed=None, ctx=None, vp=True):
        c = ctx or b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
        pg = c.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if seed:
            pg.add_init_script("if(!localStorage.getItem('__seeded')){localStorage.setItem('__seeded','1');" + seed + "}")
        pg.goto(URL)
        pg.wait_for_timeout(500)
        pg.evaluate("localStorage.setItem('gt-v','74')")  # hide what's-new sheet
        return pg, errs, c

    def click_ask(pg, label):
        pg.evaluate("(l)=>{const b=[...document.querySelectorAll('#sh button[data-a=\"ask\"]')].find(x=>x.textContent.trim()===l);if(!b)throw new Error('no button '+l);b.click()}", label)
        pg.wait_for_timeout(150)

    # ---------- T1 body details persisted
    pg, errs, c = fresh()
    pg.evaluate("A.pbset()"); pg.wait_for_timeout(200)
    pg.evaluate("()=>{$('#pb-a').value='26';$('#pb-h').value='175';$('#pb-x').value='m';$('#pb-pal').value='1.4';A.pbsave()}")
    pb = pg.evaluate("JSON.parse(localStorage.getItem('gt')||'{}').pb")
    rec('T1 body details reach storage', bool(pb and pb.get('a') == 26), pb)
    # failure: sheet stays open, no false success
    pg.evaluate("A.pbset()"); pg.wait_for_timeout(200)
    pg.evaluate(FAIL_GT)
    pg.evaluate("()=>{$('#pb-a').value='40';$('#pb-h').value='170';$('#pb-x').value='m';$('#pb-pal').value='1.4';A.pbsave()}")
    pg.wait_for_timeout(100)
    age = pg.evaluate("S.pb&&S.pb.a")
    rec('T1b failed body save is undone in memory', age == 26, age)
    pg.evaluate(OK_SET); c.close()

    # ---------- T2 failed save rolls back, later save cannot resurrect it
    pg, errs, c = fresh()
    pg.evaluate(FAIL_GT)
    pg.evaluate("A.pro('25')"); pg.wait_for_timeout(100)
    mem = pg.evaluate("(S.pro||{})[td()]||0")
    pg.evaluate(OK_SET)
    pg.evaluate("A.ft()"); pg.wait_for_timeout(100)
    disk = pg.evaluate("(JSON.parse(localStorage.getItem('gt')||'{}').pro||{})[td()]||0")
    rec('T2 failed protein save is undone', mem == 0, f'mem={mem}')
    rec('T2b failed change is not saved later by another action', disk == 0, f'disk={disk}')
    c.close()

    # ---------- T3 discarded treadmill session stays discarded
    pg, errs, c = fresh()
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(200)
    pg.evaluate("A.tmGo('0')"); pg.wait_for_timeout(100)
    pg.evaluate("TS.t0=Date.now()-90000")
    pg.evaluate("A.tmFinish()"); pg.wait_for_timeout(200)
    st = pg.evaluate("TS&&TS.st")
    pg.evaluate("A.tmDrop()"); pg.wait_for_timeout(200)
    click_ask(pg, 'Discard'); pg.wait_for_timeout(200)
    raw = pg.evaluate("localStorage.getItem('gt-t')")
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(200)
    st2 = pg.evaluate("TS&&TS.st")
    rec('T3 discard clears gt-t', raw in (None, 'null'), f'state={st} gt-t={str(raw)[:30]}')
    rec('T3b reopening does not restore a discarded session', st2 == 'setup', st2)
    c.close()

    # ---------- T4 manual treadmill save with failing storage
    pg, errs, c = fresh()
    pg.evaluate("A.tmLog()"); pg.wait_for_timeout(250)
    pg.evaluate(FAIL_GT)
    pg.evaluate("A.tmSaveM()"); pg.wait_for_timeout(200)
    shown = pg.evaluate("document.querySelector('#o')&&document.querySelector('#o').textContent.includes('Treadmill logged')")
    n = pg.evaluate("(S.tm||[]).length")
    pg.evaluate(OK_SET)
    rec('T4 manual treadmill failure shows no success screen', (not shown) and n == 0, f'successScreen={shown} S.tm={n}')
    c.close()

    # ---------- T5 restore failure keeps old data and recovery
    pg, errs, c = fresh()
    pg.evaluate("localStorage.setItem('gt-t',JSON.stringify({segs:[[1,5,0,0]],v:5,g:0,r:0,t0:null,acc:0,paused:true,started:Date.now()-60000}))")
    pg.evaluate("S.body=[{d:td(),w:70,c:0}];sv()")
    pg.evaluate("()=>{const bk=JSON.parse(JSON.stringify(S));bk.body=[{d:td(),w:99,c:0}];bk.sp=spGet();let t=document.getElementById('bk');if(!t){t=document.createElement('textarea');t.id='bk';document.body.appendChild(t)}t.value=JSON.stringify(bk)}")
    pg.evaluate(FAIL_GT)
    pg.evaluate("A.imp()"); pg.wait_for_timeout(200)
    click_ask(pg, 'Restore')
    gtt = pg.evaluate("localStorage.getItem('gt-t')")
    w = pg.evaluate("S.body[0]&&S.body[0].w")
    pg.evaluate(OK_SET)
    rec('T5 failed restore keeps the unfinished treadmill record', gtt not in (None, 'null'), str(gtt)[:30])
    rec('T5b failed restore keeps the old data in memory', w == 70, w)
    # success path
    pg.evaluate("A.imp()"); pg.wait_for_timeout(200)
    click_ask(pg, 'Restore')
    w2 = pg.evaluate("S.body[0]&&S.body[0].w"); d2 = pg.evaluate("JSON.parse(localStorage.getItem('gt')).body[0].w"); g2 = pg.evaluate("localStorage.getItem('gt-t')")
    rec('T5c successful restore saves and then clears recovery', w2 == 99 and d2 == 99 and g2 in (None, 'null'), f'mem={w2} disk={d2} gt-t={str(g2)[:20]}')
    c.close()

    # ---------- T6 short interval not lost
    pg, errs, c = fresh()
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(200)
    pg.evaluate("A.tmGo('0')"); pg.wait_for_timeout(100)
    pg.evaluate("TS.t0=Date.now()-2200")
    pg.evaluate("A.tadj('g:1')")
    el = pg.evaluate("tsEl()")
    rec('T6 a 2.2 s interval is kept', el >= 2100, f'tsEl={el}')
    # finish: total saved == live total
    pg.evaluate("TS.t0=Date.now()-60000;A.tadj('v:0.5')")
    pg.evaluate("TS.t0=Date.now()-2000")
    live = pg.evaluate("tmStats(tsAll(),70).min*60000")
    pg.evaluate("A.tmFinish()"); pg.wait_for_timeout(150)
    saved = pg.evaluate("tmStats(TS.segs,70).min*60000")
    rec('T6b saved total equals live total', abs(saved - live) < 1500, f'live={live:.0f} saved={saved:.0f}')
    c.close()

    # ---------- T7 200 segment overflow
    pg, errs, c = fresh()
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(200)
    pg.evaluate("A.tmGo('0')"); pg.wait_for_timeout(100)
    pg.evaluate("TS.segs=Array.from({length:200},(_,i)=>[1,4+(i%2),0,0]);TS.v=7;TS.g=3;TS.r=1;TS.t0=Date.now()-120000")
    pg.evaluate("A.tadj('v:0.5')")
    r = pg.evaluate("({n:TS.segs.length,v:TS.v,last:TS.segs[199]})")
    mis = r['last'][0] > 1.0001 and r['last'][1] != 7
    rec('T7 no time is added to a segment with different settings', not mis, r)
    c.close()

    # ---------- T8 blank manual field
    pg, errs, c = fresh()
    pg.evaluate("A.tmLog()"); pg.wait_for_timeout(250)
    pg.evaluate("()=>{$('#mv0').value='';}")
    pg.evaluate("A.tmSaveM()"); pg.wait_for_timeout(200)
    n = pg.evaluate("(S.tm||[]).length")
    rec('T8 blank speed is rejected, not replaced by the old value', n == 0, f'saved={n}')
    c.close()

    # ---------- T9 edit keeps durations
    pg, errs, c = fresh()
    pg.evaluate("S.tm=[{d:td(),day:0,seg:[[12.005,5,0,0],[3.003,6,1,0]],ef:1,af:0}];sv()")
    pg.evaluate("A.tmEdit('x:0')"); pg.wait_for_timeout(250)
    pg.evaluate("A.tmSaveE()"); pg.wait_for_timeout(250)
    seg = pg.evaluate("S.tm[0].seg.map(s=>s[0])")
    rec('T9 editing metadata keeps exact durations', seg == [12.005, 3.003], seg)
    pg.evaluate("A.tmEdit('x:0')"); pg.wait_for_timeout(250)
    pg.evaluate("()=>{$('#mm0').value='20'}")
    pg.evaluate("A.tmSaveE()"); pg.wait_for_timeout(250)
    seg = pg.evaluate("S.tm[0].seg.map(s=>s[0])")
    rec('T9b an edited duration is saved as typed', seg == [20, 3.003], seg)
    c.close()

    # ---------- T10 two windows
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
    pa, _, _ = fresh(ctx=ctx)
    pb_, _, _ = fresh(ctx=ctx)
    pa.evaluate("A.pro('10')"); pa.wait_for_timeout(300)
    pb_.evaluate("A.pro('5')"); pb_.wait_for_timeout(300)
    disk = pa.evaluate("(JSON.parse(localStorage.getItem('gt')).pro||{})[td()]||0")
    rec('T10 a second window cannot erase the first window\'s entry', disk >= 10, f'protein on disk={disk}')
    # direct conflict, no storage event: write from inside page B
    pb_.evaluate("()=>{const o=JSON.parse(localStorage.getItem('gt'));o.pro={};o.pro[td()]=77;localStorage.setItem('gt',JSON.stringify(o))}")
    pb_.evaluate("A.pro('5')"); pb_.wait_for_timeout(300)
    disk = pb_.evaluate("(JSON.parse(localStorage.getItem('gt')).pro||{})[td()]||0")
    rec('T10b a write over newer data is refused', disk == 77, f'disk={disk}')
    ctx.close()

    # ---------- T11 loadTS guard
    pg, errs, c = fresh()
    ok = pg.evaluate("()=>{const g=Storage.prototype.getItem;Storage.prototype.getItem=function(k){if(k==='gt-t')throw new DOMException('x','SecurityError');return g.call(this,k)};try{loadTS();return true}catch(e){return false}finally{Storage.prototype.getItem=g}}")
    rec('T11 loadTS survives blocked storage', ok)
    c.close()

    # ---------- T12 Save screen survives reload
    pg, errs, c = fresh()
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(200)
    pg.evaluate("A.tmGo('0')"); pg.wait_for_timeout(100)
    pg.evaluate("TS.t0=Date.now()-90000;A.tmFinish()"); pg.wait_for_timeout(200)
    pg.reload(); pg.wait_for_timeout(500)
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(250)
    st = pg.evaluate("TS&&TS.st")
    rec('T12 reload returns to the Save screen', st == 'save', st)
    c.close()

    # ---------- T13 older sessions
    pg, errs, c = fresh()
    pg.evaluate("S.tm=Array.from({length:15},(_,i)=>({d:ymd(new Date(Date.now()-(20-i)*864e5)),day:0,seg:[[10,5,0,0]],ef:1,af:0}));sv()")
    n1 = pg.evaluate("(cardioTab().match(/data-a=\"tmDel\"/g)||[]).length")
    has = pg.evaluate("cardioTab().includes('data-a=\"tmMore\"')")
    pg.evaluate("typeof A.tmMore==='function'&&A.tmMore()")
    n2 = pg.evaluate("(cardioTab().match(/data-a=\"tmDel\"/g)||[]).length")
    rec('T13 all older sessions can be reached', n1 == 12 and has and n2 == 15, f'before={n1} button={has} after={n2}')
    c.close()

    # ---------- T14 rest vibration
    pg, errs, c = fresh()
    ok = pg.evaluate("()=>{if(typeof rbuz!=='function')return 'no rbuz';let n=0;navigator.vibrate=()=>{n++;return true};localStorage.setItem('gt-vib','0');rbuz([1]);const off=n;localStorage.setItem('gt-vib','1');rbuz([1]);return off===0&&n===1&&insSet().includes('Rest vibration')}")
    rec('T14 rest vibration switch works', ok is True, ok)
    c.close()

    # ---------- T15 what's new
    pg, errs, c = fresh()
    pg.evaluate("document.getElementById('ob')&&document.getElementById('ob').remove();localStorage.setItem('gt-v','72');whatsNew()"); pg.wait_for_timeout(200)
    v = pg.evaluate("localStorage.getItem('gt-v')")
    txt = pg.evaluate("$('#sh').textContent.slice(0,120)")
    rec('T15 release notes marker is v74', v == '74' and 'Body fat, a better resting rate' in pg.evaluate("$('#sh').textContent"), f'{v} {txt[:60]}')
    c.close()

    # ---------- T16 normal flows still work
    pg, errs, c = fresh()
    # live treadmill normal save
    pg.evaluate("A.tmStart()"); pg.wait_for_timeout(200)
    pg.evaluate("A.tmGo('0')"); pg.wait_for_timeout(100)
    pg.evaluate("TS.t0=Date.now()-120000;A.tadj('v:0.5')")
    pg.evaluate("TS.t0=Date.now()-90000;A.tmFinish()"); pg.wait_for_timeout(150)
    pg.evaluate("A.tmSave()"); pg.wait_for_timeout(250)
    n = pg.evaluate("S.tm.length"); disk = pg.evaluate("JSON.parse(localStorage.getItem('gt')).tm.length"); g = pg.evaluate("localStorage.getItem('gt-t')")
    segs = pg.evaluate("S.tm[0].seg.length")
    pg.evaluate("tmClose()")
    rec('T16 live treadmill save works', n == 1 and disk == 1 and g in (None, 'null') and segs == 2, f'mem={n} disk={disk} segs={segs}')
    # manual treadmill normal save
    pg.evaluate("A.tmLog()"); pg.wait_for_timeout(250)
    pg.evaluate("A.tmSaveM()"); pg.wait_for_timeout(250)
    n = pg.evaluate("S.tm.length"); disk = pg.evaluate("JSON.parse(localStorage.getItem('gt')).tm.length")
    pg.evaluate("tmClose()")
    rec('T16b manual treadmill save works', n == 2 and disk == 2, f'mem={n} disk={disk}')
    # strength session: begin, log all sets, finish
    pg.evaluate("begin(S.cur)"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{let g=0;while(SS&&g++<80){const it=SS.items[SS.i];if(!it)break;if(SS.loadMissing){SS.w=20;SS.loadMissing=0}if((SS.sets[it.id]||[]).length>=it.n){break}logSet();}}")
    pg.wait_for_timeout(200)
    done = pg.evaluate("SS?setsDone(SS):-1")
    pg.evaluate("if(SS)fin()"); pg.wait_for_timeout(300)
    nl = pg.evaluate("S.log.length"); dl = pg.evaluate("JSON.parse(localStorage.getItem('gt')).log.length"); rs = pg.evaluate("localStorage.getItem('gt-s')")
    rec('T16c strength session saves and clears recovery', nl >= 1 and dl == nl and rs in (None, 'null'), f'sets={done} log={nl}/{dl} gt-s={str(rs)[:15]}')
    # strength failure keeps the session
    pg.evaluate("begin(S.cur)"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{if(SS.loadMissing){SS.w=20;SS.loadMissing=0}logSet()}")
    before = pg.evaluate("S.log.length")
    pg.evaluate(FAIL_GT)
    pg.evaluate("fin()"); pg.wait_for_timeout(200)
    after = pg.evaluate("S.log.length"); still = pg.evaluate("!!SS")
    pg.evaluate(OK_SET)
    rec('T16d failed workout save keeps the session and adds no log entry', after == before and still, f'before={before} after={after} session={still}')
    # backup round trip
    pg.evaluate("tab='p'")
    pg.evaluate("()=>{let t=document.getElementById('bk');if(!t){t=document.createElement('textarea');t.id='bk';document.body.appendChild(t)}A.exp()}"); pg.wait_for_timeout(150)
    rec('T16e no page errors in normal flows', not errs, errs[:2])
    c.close()
    b.close()

fails = [k for k, (ok, _) in res.items() if not ok]
print('\nSUMMARY', len(res) - len(fails), 'passed,', len(fails), 'failed')
print('failed:', fails)
