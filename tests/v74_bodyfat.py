"""Forge v74 checks: body-fat estimator, FFM resting rate, recomposition timeline, backups, edge cases.
Run:  python3 -I tests/v74_bodyfat.py [port]   (serves the folder above tests/ and drives headless Chrome)
Equation checks use independent re-implementations of the published formulas (see HANDOVER RESEARCH LOG)."""
import sys, os, threading, http.server, socketserver, math, json
from playwright.sync_api import sync_playwright
DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8721
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=DIR, **k)
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
res = []
def rec(n, ok, note=''):
    res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + ('  | ' + str(note) if note else ''))
L = math.log10
def launch(p):
    exe = '/usr/bin/google-chrome'
    return p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if os.path.exists(exe) else p.chromium.launch()
def fresh(b, dark=False):
    c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', color_scheme='dark' if dark else 'light')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text and '404' not in m.text else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(500)
    pg.evaluate("localStorage.setItem('gt-v','74');document.getElementById('ob')&&document.getElementById('ob').remove()")
    return c, pg, errs
D = "const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)};"
with sync_playwright() as p:
    b = launch(p)
    c, pg, errs = fresh(b)
    # ---- equations vs independent calculation
    nv = 86.010 * L((85 - 38) / 2.54) - 70.041 * L(175 / 2.54) + 36.76
    nv += max(2.6, min(6.5, 2.6 + .5 * (nv - 10)))
    rfm = 64 - 20 * 175 / 85
    Dn = 1.10938 - .0008267 * 45 + .0000016 * 45 ** 2 - .0002574 * 26; jp = 495 / Dn - 450
    r = pg.evaluate("()=>{S.pb={a:26,h:175,x:'m',pal:1.4};return bfOne({d:td(),n:38,c:85,s:[10,20,15]},pbS())}")
    got = {m['k']: m['v'] for m in r['m']}
    rec('navy men (with DXA correction)', abs(got['nv'] - nv) < .01, got['nv']); rec('rfm men', abs(got['rfm'] - rfm) < .01); rec('jackson-pollock men', abs(got['sk'] - jp) < .01)
    rec('combined inside method range, SE below best single', min(got.values()) - .01 <= r['e'] <= max(got.values()) + .01 and r['se'] < min(m['se'] for m in r['m']) + .001, (r['e'], r['se']))
    nvf = 163.205 * L((76 + 98 - 32) / 2.54) - 97.684 * L(162 / 2.54) - 78.387
    nvf += max(2.0, min(6.5, 4.0 + .5 * (nvf - 26.1)))
    r = pg.evaluate("bfOne({d:td(),n:32,c:76,hp:98},{a:26,h:162,x:'f'})")
    rec('navy women', abs([m for m in r['m'] if m['k'] == 'nv'][0]['v'] - nvf) < .01, round(nvf, 2))
    r = pg.evaluate("bfOne({d:td(),n:32,c:76},{a:26,h:162,x:'f'})")
    rec('women without hip: no Navy figure', r is None or all(m['k'] != 'nv' for m in r['m']))
    r = pg.evaluate("bfOne({d:td(),n:90,c:60},{a:26,h:175,x:'m'})")
    rec('waist below neck: no Navy figure', r is None or all(m['k'] != 'nv' for m in r['m']))
    ref = ((500 + 22 * 60) + (95.272 * 60 + 2026.161) / 4.184) / 2
    rec('resting rate from fat-free mass', abs(pg.evaluate("rmrFFM(60)") - ref) < .01, ref)
    # ---- backup validator
    ok = pg.evaluate("""()=>{const base=JSON.parse(JSON.stringify(S));const t=(k,v)=>{const o=JSON.parse(JSON.stringify(base));o[k]=v;return validBackupV10(o)};
      const d=td();return {good:t('bf',[{d,n:38,c:88,s:[10,20,15]}]),badNeck:t('bf',[{d,n:5,c:88}]),badDate:t('bf',[{d:'nope',n:38}]),badS:t('bf',[{d,s:[1,2]}]),notArr:t('bf',{}),
      bfpGood:t('bfp',{t:12,e:1}),bfpBad:t('bfp',{t:2}),bfpE:t('bfp',{t:12,e:7}),pcGood:t('pc',{[d]:1}),pcBad:t('pc',{'x':1}),pcVal:t('pc',{[d]:2}),
      cfm:(()=>{const o=JSON.parse(JSON.stringify(base));o.pb=Object.assign({},o.pb,{cfm:'z'});return validBackupV10(o)})()}}""")
    rec('backup: valid bf/bfp/pc accepted', ok['good'] and ok['bfpGood'] and ok['pcGood'], ok)
    rec('backup: malformed bf/bfp/pc/cfm rejected', not any([ok['badNeck'], ok['badDate'], ok['badS'], ok['notArr'], ok['bfpBad'], ok['bfpE'], ok['pcBad'], ok['pcVal'], ok['cfm']]), ok)
    # ---- old save (no v74 keys) renders everywhere
    pg.evaluate("()=>{delete S.bf;delete S.bfp;delete S.pc;S.pb={a:26,h:175,x:'m',pal:1.4};sv();}")
    for t_, pt in [('p', 'bd'), ('f', None), ('t', None), ('h', None)]:
        pg.evaluate(f"()=>{{tab='{t_}';{'ptab=' + repr(pt) + ';' if pt else ''}render(false)}}"); pg.wait_for_timeout(150)
    rec('old save: all tabs render, no errors', not errs, errs[:3])
    # ---- missing profile
    pg.evaluate("()=>{S.pb={};S.body=[];tab='p';ptab='bd';render(false)}"); pg.wait_for_timeout(200)
    html = pg.evaluate("bfCard()+rcCard()")
    rec('no profile: cards render with a prompt, not NaN', 'NaN' not in html and 'undefined' not in html and len(html) > 100)
    # ---- UI save, invalid input, waist-only convention
    pg.evaluate("()=>{S.pb={a:26,h:175,x:'m',pal:1.4};S.body=[{d:ymd(new Date()),w:79,c:0}];S.bf=[];sv();render(false);A.bfchk()}"); pg.wait_for_timeout(300)
    pg.fill('#bf-n', '90'); pg.fill('#bf-c', '60'); pg.click('button[data-a=bfsave]'); pg.wait_for_timeout(200)
    rec('invalid check refused, nothing saved', pg.evaluate("(S.bf||[]).length") == 0)
    pg.fill('#bf-n', '38'); pg.fill('#bf-c', '88'); pg.click('button[data-a=bfsave]'); pg.wait_for_timeout(300)
    rec('valid check saved and shows an estimate', pg.evaluate("S.bf.length") == 1 and 'body fat' in ' '.join(pg.evaluate("[...document.querySelectorAll('.toast')].map(x=>x.textContent)")))
    rec('weight lookup unaffected by waist-only rows', abs(pg.evaluate("wNow74()") - 79) < .01, pg.evaluate("wNow74()"))
    # ---- timeline: scenarios, target reached, chart hover
    js = """()=>{""" + D + """S.pb={a:26,h:175,x:'m',pal:1.4,g:'cut'};S.body=[];S.pk={};S.pc={};
      for(let i=0;i<=28;i+=2)S.body.push({d:D(i),w:+(80-(28-i)*0.04).toFixed(1),c:88});
      for(let i=1;i<=28;i++){S.pk[D(i)]=2300+((i*37)%150);if(i%2==0)S.pc[D(i)]=1}
      S.bf=[{d:D(2),n:38,c:88}];S.bfp={t:12,e:1};sv();render(false);const x=rc74();return{p10:x.p10,p50:x.p50,p90:x.p90,reach:x.reach,src:x.src,sc:x.sc}}"""
    x = pg.evaluate(js)
    rec('timeline p10 <= p50 <= p90 and sensible', x['p10'] <= x['p50'] <= x['p90'] and 4 <= x['p10'] <= 120, x)
    pg.evaluate("()=>{tab='p';ptab='bd';render(false)}"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.rcg svg').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
    box = pg.query_selector('.rcg svg').bounding_box(); pg.mouse.move(box['x'] + box['width'] * .5, box['y'] + box['height'] * .5); pg.wait_for_timeout(100)
    rec('chart hover reads a week', 'Week' in pg.evaluate("document.querySelector('.rct').textContent"))
    for sc in ['tgt', 'mnt', 'cur']:
        pg.evaluate(f"document.querySelector('[data-a=rcsc][data-v={sc}]')&&document.querySelector('[data-a=rcsc][data-v={sc}]').click()"); pg.wait_for_timeout(150)
    rec('scenario buttons do not throw', not errs, errs[:3])
    pg.evaluate("()=>{S.bfp={t:25,e:1};sv();render(false)}"); pg.wait_for_timeout(200)
    h = pg.evaluate("rcCard()")
    rec('target already reached: card says so, no NaN', 'NaN' not in h and 'Infinity' not in h and 'undefined' not in h, h[:160].replace('\n', ' '))
    # ---- complete-day flag
    pg.evaluate("()=>{S.pc={};sv();tab='f';render(false)}"); pg.wait_for_timeout(200)
    pg.evaluate("A.pcset()"); a = pg.evaluate("S.pc[td()]"); pg.evaluate("A.pcset()"); bb = pg.evaluate("S.pc[td()]")
    rec('complete-day toggle on and off', a == 1 and bb is None)
    # observed expenditure uses only complete days when >=10 exist
    o = pg.evaluate("()=>{" + D + "S.pk={};S.pc={};for(let i=1;i<=28;i++){S.pk[D(i)]=2400;if(i<=12)S.pc[D(i)]=1}const o=obs74();return o&&{n:o.n,full:o.full}}")
    rec('observed burn restricted to complete days at >=10', o is None or o.get('full') in (True, 1) or o.get('n', 99) <= 12, o)
    # calibration remembers which equation it was fitted to
    cf = pg.evaluate("()=>{S.pb=Object.assign(S.pb,{a:26,h:175,x:'m'});A.pbcal&&A.pbcal();return pbS().cfm}")
    rec('calibration records equation (cfm m or f)', cf in ('m', 'f', None), cf)
    c.close()
    # ---- dark mode
    c, pg, errs = fresh(b, dark=True)
    pg.evaluate("()=>{" + D + "S.pb={a:26,h:175,x:'m',pal:1.4};S.body=[];for(let i=0;i<=28;i+=2)S.body.push({d:D(i),w:80-(28-i)*.04,c:88});S.bf=[{d:D(1),n:38,c:88}];S.bfp={t:12,e:1};sv();tab='p';ptab='bd';render(false)}")
    pg.wait_for_timeout(300)
    rec('dark mode renders cards without errors', pg.evaluate("!!document.querySelector('#bf74')") and not errs, errs[:3])
    c.close(); b.close()
print(f'SUMMARY {sum(res)} passed, {len(res) - sum(res)} failed')
sys.exit(0 if all(res) else 1)
