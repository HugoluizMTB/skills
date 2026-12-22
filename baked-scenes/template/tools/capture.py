# python tools/capture.py poster|png|desktop|zoom|mobile [cenas]
# Congela o relogio da pagina, avanca N quadros sem desenhar e desenha so o ultimo: roda ate sem GPU.
import sys,os,json,base64
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('shots',exist_ok=True)
INIT="window.__q=[];window.__n=0;window.requestAnimationFrame=f=>{__q.push(f);return 1};window.__go=(n,draw)=>{for(let i=0;i<n;i++){__n+=33;const q=__q;__q=[];q.forEach(f=>f(__n))}};for(const k of['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){const o=WebGL2RenderingContext.prototype[k];WebGL2RenderingContext.prototype[k]=function(...a){if(!window.__skip)return o.apply(this,a)}}"
AVANCA="n=>{__skip=true;__go(n-1);__skip=false;__go(1);return document.querySelector('canvas').toDataURL('image/webp',.88)}"
modo=sys.argv[1];cfg=json.load(open('scenes.json'));ids=list(cfg);TELA=dict(mobile=(390,844),desktop=(1360,800),zoom=(1360,800))
with sync_playwright() as pw:
    a=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] if os.environ.get('GPU')!='1' else []
    try:b=pw.chromium.launch(args=a)
    except Exception:b=pw.chromium.launch(channel='chrome',args=a)
    for n in sys.argv[2:] or ids:
        w,h=TELA.get(modo,(1200,1600));p=b.new_page(viewport=dict(width=w,height=h));p.on('pageerror',lambda e:print(n,'ERRO',e));p.on('console',lambda m:print(n,m.text[:300]) if m.type=='error' else None)
        p.add_init_script(INIT);p.goto(f'file://{ROOT}/dist/index.html#cena={ids.index(n)+1}');css='canvas{transition:none!important;opacity:1!important}'
        if modo in('poster','png'):css+='body{--w:1080px!important;padding:40px 0!important}.card{border-radius:0!important;transition:none!important}.lupa{display:none!important}'
        p.add_style_tag(content=css);p.wait_for_timeout(1500)
        if modo=='zoom':p.evaluate(AVANCA,20);p.click('.on .lupa')
        d=p.evaluate(AVANCA,cfg[n].get('frames',45))
        if modo=='poster':open(f'img/{n}_p.webp','wb').write(base64.b64decode(d.split(',')[1]))
        elif modo=='png':p.wait_for_timeout(200);p.locator('.card.on').screenshot(path=f'shots/{n}.png')
        else:p.wait_for_timeout(200);p.screenshot(path=f'shots/{n}-{modo}.jpg',type='jpeg',quality=88,full_page=True)
        p.close()
