// Quality gate. node engine/check.js episodes/NNN-x.json  -> exits 1 with reasons if the script is broken or too close to recent ones.
import { readFileSync, readdirSync } from 'node:fs'
import { basename, dirname } from 'node:path'
import { POSES, FACES, PROPS } from './rig.js'
import { SETS } from './sets.js'
const f = process.argv[2], ep = JSON.parse(readFileSync(f)), err = [], B = ep.beats || []
const SFX = [...readFileSync(new URL('./audio.py', import.meta.url), 'utf8').split('SFX = {')[1].split('\n}')[0].matchAll(/^\s+"(\w+)"/gm)].map(m => m[1])
const FX = ['hearts', 'anger', 'sweat', 'question', 'exclaim', 'sparkle', 'steam', 'zzz', 'crumbs', 'rays', 'card'], CAMS = ['two', 'wide', 'lolo', 'tuk', 'loloMid', 'tukMid', 'low', 'table'], MOODS = ['playful', 'sweet', 'sneaky', 'sleepy', 'rainy', 'bouncy']
const LISTS = [['pose', Object.keys(POSES)], ['face', Object.keys(FACES)], ['hold', PROPS], ['look', ['other', 'away', 'cam', 'left', 'right', 'up', 'down']]]
if (ep.id !== basename(f, '.json')) err.push('id must equal the file name')
for (const k of ['hook', 'title', 'caption']) for (const l of ['hi', 'en']) if (!ep[k]?.[l]) err.push(`missing ${k}.${l}`)
if (!MOODS.includes(ep.music)) err.push(`music must be one of ${MOODS}`)
if (!SETS[B[0]?.set]) err.push('beat 0 must name a set')
if (!B[0]?.line) err.push('beat 0 should speak: a silent opening loses viewers') 
let words = 0, silent = 0, len = 0
B.forEach((b, i) => {
  const bad = m => err.push(`beat ${i}: ${m}`)
  if (b.set && !SETS[b.set]) bad(`set "${b.set}"`)
  const cam = typeof b.cam === 'object' ? b.cam.mode : b.cam; if (cam && !CAMS.includes(cam)) bad(`cam "${cam}"`)
  for (const w of ['lolo', 'tuk']) if (b[w] && b[w] !== 'exit') for (const [k, ok] of LISTS) if (b[w][k] && !ok.includes(b[w][k])) bad(`${w}.${k} "${b[w][k]}"`)
  for (const s of [].concat(typeof b.sfx === 'string' ? [b.sfx] : b.sfx || [])) if (!SFX.includes([].concat(s)[0])) bad(`sfx "${s}"`)
  for (const x of [].concat(b.fx || [])) if (!FX.includes(x.k || x)) bad(`fx "${x.k || x}"`)
  for (const t of b.table || []) if (!PROPS.includes(t.p || t)) bad(`table prop "${t.p || t}"`)
  if (b.line) { if (!['lolo', 'tuk'].includes(b.who)) bad('line needs who'); if (!/[\u0900-\u097F]/.test(b.line.hi?.say || '')) bad('line.hi.say must be Devanagari'); if (!b.line.hi?.cap || !b.line.en) bad('needs line.hi.cap and line.en'); const n = (b.line.hi?.cap || '').split(/\s+/).length; if (n > 8) bad(`${n} words; keep lines to 8 or fewer`); words += n; len += .5 + n * .33 }
  else { silent++; len += b.wait || .6; if (b.wait > 2) bad('pause over 2s') }
})
if (len < 9 || len > 30) err.push(`about ${len.toFixed(0)}s long; aim for 12-25`)
if (silent < 2) err.push('needs at least 2 silent reaction beats')
if (new Set(B.map(b => typeof b.cam === 'object' ? b.cam?.mode : b.cam).filter(Boolean)).size < 3) err.push('use at least 3 different camera framings')
// variety against the last 9 episodes
const norm = s => new Set((s || '').toLowerCase().replace(/[^\p{L}\p{M}\p{N} ]/gu, '').split(/\s+/).filter(w => w.length > 2)), sim = (a, b) => { const x = norm(a), y = norm(b), n = [...x].filter(w => y.has(w)).length; return n / Math.max(1, Math.min(x.size, y.size)) }
const text = e => e.beats.map(b => b.line?.en || '').join(' ')
const older = readdirSync(dirname(f)).filter(n => n.endsWith('.json') && n < basename(f)).sort().map(n => JSON.parse(readFileSync(`${dirname(f)}/${n}`)))
for (const o of older) if (sim(ep.hook?.en, o.hook?.en) > .7 || sim(text(ep), text(o)) > .6) err.push(`too similar to ${o.id}`)
const last = older.slice(-2); if (last.length === 2 && last.every(o => o.beats[0].set === B[0]?.set)) err.push(`third episode in a row in "${B[0].set}"`)
if (last.length === 2 && last.every(o => o.music === ep.music)) err.push(`third episode in a row with "${ep.music}" music`)
const shells = [...older.slice(-3), ep].filter(e => e.beats.at(-1).tuk?.shell).length; if (shells > 2) err.push('shell-hide ending used too often lately')
if (err.length) { console.error(`${ep.id}: REJECTED\n - ` + err.join('\n - ')); process.exit(1) } console.log(`${ep.id}: ok (~${len.toFixed(0)}s, ${B.length} beats, ${words} words)`)
