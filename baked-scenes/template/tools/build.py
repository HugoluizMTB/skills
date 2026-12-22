# Junta tudo num HTML so (dist/index.html), que abre offline.
import base64,json,os,subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);os.makedirs('dist',exist_ok=True)
subprocess.run(['node_modules/.bin/esbuild','web/app.js','--bundle','--minify','--format=iife','--target=es2021','--outfile=dist/app.js','--log-level=warning'],check=True)
b=lambda p:base64.b64encode(open(p,'rb').read()).decode();h=open('web/shell.html').read();cfg=json.load(open('scenes.json'))
im={f[:-5]:'data:image/webp;base64,'+b('img/'+f) for f in sorted(os.listdir('img')) if f.endswith('.webp')};im['cam']=json.load(open('img/cam.json'));im['cfg']=cfg
ic=dict(lupa=open('node_modules/@phosphor-icons/core/assets/bold/magnifying-glass-plus-bold.svg').read().replace('<svg ','<svg aria-hidden="true" fill="currentColor" '))
for k,v in {'TITULO':os.environ.get('TITLE','Scenes'),'FONTE':b('node_modules/@fontsource-variable/dm-sans/files/dm-sans-latin-opsz-normal.woff2'),'IMG':json.dumps(im),'IC':json.dumps(ic),'JS':open('dist/app.js').read().replace('</script','<\\/script')}.items():h=h.replace(f'@@{k}@@',v)
os.remove('dist/app.js');open('dist/index.html','w').write(h);print('dist/index.html',len(h)//1024,'KB')
