// Draws the film with a headless Chromium of its own and encodes it with FFmpeg. No npm packages.
//   node render.mjs proof [seconds ...]   contact sheet in out/proof.png (and one PNG per time asked)
//   node render.mjs preview               out/preview.html, a page with a scrubber
//   node render.mjs final <name.mp4> [--workers 4] [--samples 3]
import { spawn, spawnSync } from 'node:child_process'
import { createRequire } from 'node:module'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'

const HERE = import.meta.dirname, at = (...p) => path.join(HERE, ...p)
const { timeline } = createRequire(import.meta.url)('./timeline.js')
const film = JSON.parse(fs.readFileSync(at('film.json'))), [mode, ...rest] = process.argv.slice(2)
const flag = (name, fallback) => { const i = rest.indexOf('--' + name); return i < 0 ? fallback : Number(rest.splice(i, 2)[1]) }
const die = m => { console.error('ERROR: ' + m); process.exit(1) }

function run(cmd, args) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', cwd: HERE, maxBuffer: 1 << 26 })
  if (r.error || r.status) die(`${cmd} failed: ${r.error?.message || r.stderr.slice(-1500)}`)
  return r.stdout
}

function browser() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH
  const caches = [path.join(os.homedir(), 'Library/Caches/ms-playwright'), path.join(os.homedir(), '.cache/ms-playwright')]
  for (const c of caches.filter(fs.existsSync)) {
    for (const d of fs.readdirSync(c).filter(d => d.startsWith('chromium_headless_shell-')).sort().reverse())
      for (const sub of fs.readdirSync(path.join(c, d))) for (const exe of ['chrome-headless-shell', 'headless_shell']) {
        const p = path.join(c, d, sub, exe); if (fs.existsSync(p)) return p
      }
  }
  for (const p of ['/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/google-chrome']) if (fs.existsSync(p)) return p
  die('no headless Chromium found. Run `npx playwright install chromium-headless-shell` or set CHROME_PATH.')
}

// Clips become numbered JPEGs at the film's own size and frame rate, kept in .cache until the clip changes.
function clips(T) {
  film.scenes.forEach((s, i) => {
    if (s.type !== 'clip' || !s.src) return
    const src = at(s.src); if (!fs.existsSync(src)) die(`scene ${i + 1}: ${s.src} not found`)
    const from = s.from || 0, key = `${path.basename(s.src).replace(/\W+/g, '-')}-${Math.round(fs.statSync(src).mtimeMs)}-${T.width}x${T.height}-${T.fps}-${from}-${s.duration}`
    s.folder = '.cache/' + key; const dir = at(s.folder)
    if (!fs.existsSync(dir)) {
      const tmp = dir + '.part'; fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp, { recursive: true })
      run('ffmpeg', ['-v', 'error', '-ss', String(from), '-i', src, '-t', String(s.duration), '-vf', `fps=${T.fps},scale=${T.width}:${T.height}:force_original_aspect_ratio=increase:flags=lanczos,crop=${T.width}:${T.height}`, '-q:v', '2', path.join(tmp, '%05d.jpg')])
      fs.renameSync(tmp, dir)
    }
    s.frames = fs.readdirSync(dir).length
    if (s.frames < Math.floor(s.duration * T.fps) - 1) console.warn(`scene ${i + 1}: the clip ends early, its last frame will freeze`)
  })
}

async function open() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'film-'))
  const proc = spawn(browser(), ['--headless', '--no-first-run', '--hide-scrollbars', '--allow-file-access-from-files', '--user-data-dir=' + dir, '--remote-debugging-port=0', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
  const close = async () => { proc.kill(); await new Promise(r => setTimeout(r, 300)); fs.rmSync(dir, { recursive: true, force: true, maxRetries: 5 }) }
  try {
    const port = await new Promise((ok, no) => { let log = ''; const timer = setTimeout(() => no(Error('the browser did not start: ' + log.slice(-400))), 20000)
      proc.on('error', no); proc.stderr.on('data', d => { log += d; const m = log.match(/ws:\/\/[^:]+:(\d+)\//); if (m) { clearTimeout(timer); ok(m[1]) } }) })
    const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page')
    const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no })
    let id = 0; const waiting = new Map(), loaded = []
    ws.onmessage = m => { const d = JSON.parse(m.data); if (d.method === 'Page.loadEventFired') loaded.forEach(f => f()); const w = waiting.get(d.id); if (w) { waiting.delete(d.id); d.error ? w.no(Error(d.error.message)) : w.ok(d.result) } }
    const send = (method, params = {}) => new Promise((ok, no) => { waiting.set(++id, { ok, no }); ws.send(JSON.stringify({ id, method, params })) })
    const evaluate = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value }
    const T = timeline(film)
    await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: T.width, height: T.height, deviceScaleFactor: 1, mobile: false })
    const ready = new Promise(r => loaded.push(r)); await send('Page.navigate', { url: 'file://' + at('page.html') }); await ready
    await evaluate(`setup(${JSON.stringify(film)}, ${JSON.stringify(assets(false))}).then(() => true)`)
    const shot = async (t, format = 'jpeg') => { await evaluate(`draw(${t}).then(() => true)`); return Buffer.from((await send('Page.captureScreenshot', format === 'png' ? { format } : { format, quality: 95 })).data, 'base64') }
    return { shot, close }
  } catch (e) { await close(); throw e }
}

function assets(inline) {
  for (const k of ['logo', 'font']) if (!fs.existsSync(at(film.brand[k]))) die(`brand.${k}: ${film.brand[k]} not found`)
  return { logoSvg: fs.readFileSync(at(film.brand.logo), 'utf8').replace(/<\?xml.*?\?>/, ''), fontUrl: inline ? 'data:font/ttf;base64,' + fs.readFileSync(at(film.brand.font), 'base64') : film.brand.font }
}

async function shoot(jobs, workers, format) {
  let next = 0, done = 0, failed = false
  await Promise.all(Array.from({ length: Math.min(workers, jobs.length) }, async () => {
    const page = await open()
    try { while (next < jobs.length && !failed) { const [t, file] = jobs[next++]; fs.writeFileSync(file, await page.shot(t, format)); if (++done % 200 === 0) console.log(`${done}/${jobs.length}`) } }
    catch (e) { failed = true; throw e } finally { await page.close() }
  }))
}

const T = timeline(film); fs.mkdirSync(at('out'), { recursive: true })
if (mode === 'proof') {
  clips(T)
  const asked = rest.map(Number), times = asked.length ? asked : T.scenes.flatMap(s => [.12, .5, .93].map(p => s.start + p * s.duration))
  if (times.some(Number.isNaN)) die('proof takes times in seconds')
  const dir = at('.cache/proof'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true })
  const jobs = times.map((t, i) => [t, path.join(dir, String(i).padStart(3, '0') + '.png')]); await shoot(jobs, 2, 'png')
  const cols = Math.min(asked.length ? 5 : 6, times.length)
  run('ffmpeg', ['-v', 'error', '-y', '-i', path.join(dir, '%03d.png'), '-vf', `scale=${T.width > T.height ? 480 : 300}:-2,tile=${cols}x${Math.ceil(times.length / cols)}:padding=10:color=0x808080`, '-frames:v', '1', at('out/proof.png')])
  if (asked.length) jobs.forEach(([t, f]) => fs.copyFileSync(f, at(`out/proof-${t}s.png`)))
  console.log(at('out/proof.png'), times.map(t => t.toFixed(1)).join(' '))
} else if (mode === 'preview') {
  clips(T); film.scenes.forEach(s => { if (s.folder) s.folder = '../' + s.folder })
  const json = x => JSON.stringify(x).replaceAll('<', '\\u003c'), ui = `<style>#ui{position:fixed;left:0;right:0;bottom:0;display:flex;gap:12px;padding:12px;background:#15181d;color:#fff;font:14px system-ui}#ui input{flex:1}</style><div id="ui"><button>Play</button><input aria-label="Time" type="range" min="0" max="${T.duration}" step="0.01" value="0"><output>0.00</output></div>
<script>setup(${json(film)},${json(assets(true))}).then(T=>{const [b,r,o]=document.querySelector('#ui').children;let on=false,last=0;const fit=()=>{const k=Math.min(innerWidth/T.width,(innerHeight-50)/T.height);root.style.transform='scale('+k+')';root.style.left=(innerWidth-T.width*k)/2+'px'};onresize=fit;fit()
const show=()=>{o.value=(+r.value).toFixed(2);return draw(+r.value)};r.oninput=show;show();b.onclick=()=>{on=!on;b.textContent=on?'Pause':'Play';last=performance.now();if(on)step()}
const step=async()=>{if(!on)return;const n=performance.now();r.value=(+r.value+(n-last)/1000)%T.duration;last=n;await show();requestAnimationFrame(step)}})</script>`
  const html = fs.readFileSync(at('page.html'), 'utf8').replace('<script src="timeline.js"></script>', () => `<script>${fs.readFileSync(at('timeline.js'), 'utf8')}</script>`).replace('<!-- preview -->', () => ui)
  fs.writeFileSync(at('out/preview.html'), html); console.log(at('out/preview.html'))
} else if (mode === 'final') {
  const workers = flag('workers', 4), samples = flag('samples', 3), name = rest[0]
  if (!name || path.basename(name) !== name || !name.endsWith('.mp4')) die('usage: node render.mjs final <name.mp4>')
  if (![workers, samples].every(n => Number.isInteger(n) && n > 0)) die('--workers and --samples are whole numbers above zero')
  const file = at('out', name); if (fs.existsSync(file)) die(`${file} exists. Use a new name so no version is lost.`)
  clips(T); fs.mkdirSync(at('.cache'), { recursive: true }); fs.writeFileSync(at('.cache/timeline.json'), JSON.stringify({ ...T, audio: film.audio || {} }))
  run(process.env.PYTHON || 'python3', [at('score.py')])
  const dir = at('.cache/frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true })
  // Motion blur: each frame is the average of a few instants inside half a frame.
  const total = Math.round(T.duration * T.fps), jobs = []
  for (let f = 0; f < total; f++) for (let k = 0; k < samples; k++) jobs.push([(f + k / samples / 2) / T.fps, path.join(dir, String(f * samples + k).padStart(6, '0') + '.jpg')])
  const began = Date.now(); console.log(`${total} frames, ${samples} samples each`); await shoot(jobs, workers, 'jpeg')
  const blur = samples > 1 ? `tmix=frames=${samples},select='not(mod(n+1,${samples}))',setpts=N/${T.fps}/TB,` : ''
  const nvidia = process.env.VIDEO_GPU === '1', codec = nvidia ? ['-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '18', '-b:v', '0'] : ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17']
  const spoken = film.audio?.music || film.audio?.voice?.length || film.scenes.some(s => s.src && s.sound !== false)
  // Loudness in two passes: measure the mix, then apply one steady gain.
  const target = `loudnorm=I=${spoken ? -14 : -20}:TP=-1.5:LRA=11`
  const log = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', at('.cache/mix.wav'), '-af', target + ':print_format=json', '-f', 'null', '-'], { encoding: 'utf8' }).stderr
  const m = JSON.parse(log.slice(log.lastIndexOf('{'), log.lastIndexOf('}') + 1))
  const loudness = Number.isFinite(Number(m.input_i)) ? `${target}:linear=true:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}` : 'anull'
  run('ffmpeg', ['-v', 'error', '-n', '-framerate', String(T.fps * samples), '-i', path.join(dir, '%06d.jpg'), '-i', at('.cache/mix.wav'), '-vf', `scale=in_color_matrix=bt601:in_range=pc:flags=accurate_rnd+full_chroma_int,format=gbrp,${blur}scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709`, '-r', String(T.fps), '-frames:v', String(total),
    ...codec, '-profile:v', 'high', '-g', String(T.fps * 2), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    '-af', loudness, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', String(total / T.fps), '-movflags', '+faststart', file])
  fs.rmSync(dir, { recursive: true, force: true }); console.log(`${file} in ${((Date.now() - began) / 1000).toFixed(0)} s`)
} else die('usage: node render.mjs proof [seconds ...] | preview | final <name.mp4> [--workers 4] [--samples 3]')
