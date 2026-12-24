// The one table of times. The picture (page.html) and the sound (score.py) both read it.
const SIZES = { '9:16': [1080, 1920], '4:5': [1080, 1350], '1:1': [1080, 1080], '16:9': [1920, 1080] }
const TYPES = ['clip', 'chat', 'list', 'title', 'end']

function rowTimes(scene) {
  // Rows arrive faster and faster, and all of them land before the last second.
  const n = scene.rows.length, span = Math.max(0.5, scene.duration - 1.6)
  return scene.rows.map((_, i) => 0.15 + span * Math.pow(i / Math.max(1, n - 1), 0.62))
}

function timeline(film) {
  const size = SIZES[film.format]
  if (!size) throw Error(`format must be one of ${Object.keys(SIZES).join(', ')}`)
  let at = 0
  const events = []
  const scenes = film.scenes.map((scene, index) => {
    if (!TYPES.includes(scene.type)) throw Error(`scene ${index + 1}: unknown type "${scene.type}"`)
    if (!(scene.duration > 0)) throw Error(`scene ${index + 1}: needs a duration in seconds`)
    const s = { ...scene, index, start: at, end: at + scene.duration }
    for (const m of scene.messages || []) {
      const last = Math.max(m.at, m.approve?.at || 0)
      if (last >= scene.duration) throw Error(`scene ${index + 1}: something happens at ${last}s, after its ${scene.duration}s end`)
      if (m.from === 'app') events.push({ t: at + m.at, sound: 'arrive' })
      if (m.approve) events.push({ t: at + m.approve.at, sound: 'tap' }, { t: at + m.approve.at + 0.15, sound: 'done' })
    }
    if (scene.type === 'list') { s.times = rowTimes(scene); events.push({ t: at + s.times.at(-1) + 0.4, sound: 'done' }) }
    if (scene.type === 'end') events.push({ t: at + 0.1, sound: 'end' })
    at = s.end
    return s
  })
  return { width: size[0], height: size[1], fps: film.fps, duration: at, scenes, events }
}

if (typeof module !== 'undefined') module.exports = { timeline }
