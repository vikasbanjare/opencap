// timeline.json -> video frames. Usage: node render.js <timeline> <mix.wav> <out.mp4> | --still t1,t2 <outdir>
import { createCanvas, GlobalFonts } from '@napi-rs/canvas'
import { spawn } from 'node:child_process'
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { once } from 'node:events'
import { drawActor, blankActor, POSES, FACES, INK, heart, star, drawProp, PROPS, PLUSH } from './rig.js'
import { drawPlush } from './plush.js'
import { SETS } from './sets.js'
const F = new URL('../node_modules/@fontsource/baloo-2/files/', import.meta.url).pathname
for (const s of ['latin', 'latin-ext', 'devanagari']) GlobalFonts.registerFromPath(`${F}baloo-2-${s}-800-normal.woff2`, s === 'devanagari' ? 'BalooDev' : s === 'latin' ? 'Baloo' : 'BalooExt')
const FONT = 'Baloo, BalooDev, BalooExt', W = 1080, H = 1920, TAU = Math.PI * 2
const [, , tlPath, a2, a3] = process.argv, still = a2 === '--still'
const tl = JSON.parse(readFileSync(tlPath)), { fps, dur, beats } = tl
const cv = createCanvas(W, H), c = cv.getContext('2d')
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t, back = u => 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2, ease = u => u < .5 ? 2 * u * u : 1 - (2 - 2 * u) ** 2 / 2
const hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s) }

// --- static backgrounds are painted once; a blurred copy gives close-ups shallow depth of field ---
const BGW = 2200, BGH = 2500, BX = 1100, BY = 1650, cache = {}
function bgCanvas(name, t, soft) {
  const S = SETS[name], key = name + (soft ? 's' : '') + (S.live ? Math.floor(t * 10) : '')
  if (cache[key]) return cache[key]
  if (S.live) for (const k of Object.keys(cache)) if (k.startsWith(name + (soft ? 's' : '')) && k.length > name.length + 1) delete cache[k]
  const k = createCanvas(BGW, BGH), q = k.getContext('2d'); q.translate(BX, BY); S.bg(q, S.live ? Math.floor(t * 10) / 10 : 0)
  if (!soft) return cache[key] = k
  const s = createCanvas(BGW / 4, BGH / 4), sq = s.getContext('2d'); sq.drawImage(k, 0, 0, BGW / 4, BGH / 4)
  const b = createCanvas(BGW / 4, BGH / 4), bq = b.getContext('2d'); bq.filter = 'blur(2.2px)'; bq.drawImage(s, 0, 0); return cache[key] = b
}

// --- state ---
const NUM = Object.keys(blankActor()), A = {}, V = {}, G = {}
for (const w of ['lolo', 'tuk']) { A[w] = blankActor(); V[w] = {}; G[w] = { on: false, x: w === 'lolo' ? -215 : 215, y: 0, pose: 'idle', face: 'neutral', hold: null, holdN: 1, look: null, walk: { p: 0, k: 0 }, hopT: -9 } }
let set = 'living', items = [], opt = { pull: 0 }, crab = null, cam = { x: 0, y: -390, z: 1 }, camT = { ...cam }, camBase = { ...cam }, camMode = 'two', push = 0, camStart = 0, shakeT = -9, shakeA = 0, cutT = -9, setT = -9, fxs = [], bi = -1
const other = w => w === 'lolo' ? 'tuk' : 'lolo'
function snap(w) { const t = target(w); for (const k of NUM) { A[w][k] = t[k]; V[w][k] = 0 } }
function target(w) {
  const g = G[w], p = POSES[g.pose] || POSES.idle, f = FACES[g.face] || FACES.neutral, o = other(w), b = blankActor()
  Object.assign(b, { x: g.x, y: g.y, lean: p.lean || 0, sq: p.sq || 1, tilt: p.tilt || 0, headY: p.headY || 0, elbow: p.elbow ?? 24, aLx: p.aL[0], aLy: p.aL[1], aRx: p.aR[0], aRy: p.aR[1], sit: g.sit ? 1 : 0, shell: g.shell ? 1 : 0 })
  for (const k of ['brow', 'by', 'curve', 'open', 'round', 'lid', 'size', 'blush', 'puff', 'red', 'gill', 'shine']) b[k] = f[k] ?? { curve: .4, size: 1, gill: 1 }[k] ?? 0
  const L = g.look ?? (G[o].on ? 'other' : 'cam')
  b.look = L === 'other' ? Math.sign(G[o].x - g.x) * .78 : L === 'away' ? -Math.sign(G[o].x - g.x) * .85 : L === 'left' ? -.8 : L === 'right' ? .8 : 0
  b.lookY = L === 'down' ? 1 : L === 'up' ? -1 : 0; return b
}
function frameCam(mode) {
  const a = G.lolo, b = G.tuk, on = ['lolo', 'tuk'].filter(w => G[w].on), mid = on.length ? on.reduce((s, w) => s + G[w].x, 0) / on.length : 0, y = on.length ? Math.min(...on.map(w => G[w].y)) : 0
  return { two: { x: mid, y: y - 330, z: 1.08 }, wide: { x: mid * .5, y: -430, z: .8 }, lolo: { x: a.x, y: a.y - (PLUSH ? 215 : 330), z: 1.72 }, tuk: { x: b.x, y: b.y - (b.shell ? 235 : 350), z: 1.62 }, loloMid: { x: a.x * .8, y: a.y - (PLUSH ? 235 : 320), z: 1.36 }, tukMid: { x: b.x * .8, y: b.y - 330, z: 1.32 }, low: { x: mid, y: y - 390, z: 1.2 }, table: { x: 0, y: -300, z: 1.75 } }[mode] || { x: mid, y: -330, z: 1 }
}
function enterBeat(b, t) {
  const hard = !!b.set
  if (b.set) { set = b.set; items = []; opt = { pull: 0 }; setT = bi ? t : -9; for (const w of ['lolo', 'tuk']) { G[w].on = false; G[w].sit = false; G[w].shell = false; G[w].hold = null; G[w].y = PLUSH && SETS[set].counter ? (w === 'lolo' ? -150 : -45) : 0; G[w].look = null } }
  if (hard) crab = null
  if (b.crab) crab = { x: b.crab.from ?? crab?.x ?? 700, y: 60, k: 0, ...crab, ...(b.crab.from !== undefined ? { x: b.crab.from } : {}), v: b.crab.speed ?? 9, tx: b.crab.x ?? crab?.tx, ice: b.crab.ice ?? crab?.ice, y0: b.crab.y ?? crab?.y0 ?? 60 }
  if (b.table) items = b.table
  if (b.pull !== undefined) opt.pullT = b.pull
  for (const w of ['lolo', 'tuk']) { // state changes
    const s = b[w]; if (!s) continue; const g = G[w]; if (s === 'exit') { g.on = false; continue }
    const was = g.on; g.on = true; if (s.off) g.on = false
    for (const k of ['pose', 'face', 'hold', 'holdN', 'look', 'sit', 'shell', 'y']) if (s[k] !== undefined) g[k] = s[k]
    if (s.sit && s.y === undefined) g.y = -118; if (s.x !== undefined) g.x = s.x; if (s.hop) g.hopT = t
    if (!was || hard) snap(w); if (s.from !== undefined) A[w].x = s.from
  }
  const m = b.cam ? (typeof b.cam === 'string' ? { mode: b.cam } : b.cam) : null
  if (m || hard) { camMode = m?.mode || (hard ? 'two' : camMode); camBase = { ...frameCam(camMode) }; if (m?.z) camBase.z *= m.z; push = m?.push ?? .035; camStart = t; if (!m?.move) { cam = { ...camBase }; cutT = t } }
  if (b.shake) { shakeT = t; shakeA = b.shake }
  for (const f of [].concat(b.fx || [])) { const o = typeof f === 'string' ? { k: f } : f; fxs.push({ ...o, t: t + (o.at || 0), who: o.who || b.who || (G.lolo.on ? 'lolo' : 'tuk'), d: o.d || { hearts: 2, zzz: b.dur, rays: Math.min(b.dur, 1.2), card: b.dur }[o.k] || Math.min(1.5, Math.max(.8, b.dur)) }) }
}
function step(t) {
  while (bi + 1 < beats.length && t >= beats[bi + 1].start - 1e-6) { bi++; enterBeat(beats[bi], beats[bi].start) }
  fxs = fxs.filter(f => t < f.t + f.d)
  opt.pull += ((opt.pullT || 0) - opt.pull) * .2
  for (const w of ['lolo', 'tuk']) {
    const g = G[w], T = target(w), a = A[w], v = V[w], b = beats[bi]; if (b.who === w && b.voiceStart && g.pose === 'idle') { T.aRx = 70 + Math.sin(t * 7) * 14; T.aRy = 26 + Math.sin(t * 5.3) * 26 }
    if (g.pose === 'cheer') { T.aLy += Math.sin(t * 20) * 22; T.aRy -= Math.sin(t * 20) * 22 } if (g.pose === 'stomp') T.headY += Math.abs(Math.sin(t * 16)) * 12
    for (const k of NUM) { if (k === 'x') { const d = T.x - a.x, m = (g.run ? 22 : 13); a.x += clamp(d, -m, m); const mv = Math.min(1, Math.abs(d) / 24); g.walk.k += (mv - g.walk.k) * .35; g.walk.p += .36 * g.walk.k; if (mv > .5) g.walkDir = Math.sign(d); continue }
      v[k] = (v[k] || 0) * .62 + (T[k] - a[k]) * .2; a[k] += v[k] }
  }
  if (crab) { const d = crab.tx - crab.x; crab.x += clamp(d, -crab.v, crab.v); crab.k += ((Math.abs(d) > 2 ? 1 : 0) - crab.k) * .3 }
  const z = 1 + push * Math.min(1, (t - camStart) / 3), live = frameCam(camMode); // follow walkers gently
  camT = { x: lerp(camBase.x, live.x, .6), y: camBase.y, z: camBase.z * z }; for (const k of ['x', 'y', 'z']) cam[k] += (camT[k] - cam[k]) * .13
}
const blinkAt = (w, t) => { const o = w === 'lolo' ? 0 : 1.7, p = 2.9 + (w === 'lolo' ? 0 : .8), k = Math.floor((t + o) / p), u = (t + o) % p - hash(k + o) * 1.4; return (u > 0 && u < .12) || (hash(k * 3 + o) > .7 && u > .22 && u < .33) ? 1 : 0 }
function talkOf(w, t) {
  const b = beats[bi]; if (!b?.voiceStart || b.who !== w) return { on: false, v: 0, w: 0 }
  const i = Math.floor((t - b.voiceStart) * fps); if (i < 0 || i >= b.env.length) return { on: t < b.voiceStart + b.voiceDur, v: 0, w: 0 }
  const e = (b.env[i] * 2 + (b.env[i - 1] || 0) + (b.env[i + 1] || 0)) / 4; return { on: true, v: e < .1 ? 0 : clamp(.18 + e * .85), w: clamp((b.zc[i] || 0) * 3) }
}
const headPos = w => [A[w].x, A[w].y + (PLUSH ? (w === 'lolo' ? -270 : -400) : w === 'lolo' ? -400 : -465) + (A[w].shell > .5 ? 210 : 0)]
function drawFx(t) {
  for (const f of fxs) {
    const u = (t - f.t) / f.d; if (u < 0) continue; const e = t - f.t, [hx, hy] = headPos(f.who), pop = back(clamp(e / .22)), fade = clamp((1 - u) * 5), s = f.who === 'lolo' ? -1 : 1; c.save(); c.globalAlpha = fade
    if (f.k === 'hearts') for (let i = 0; i < 9; i++) { const q = e * 1.0 - i * .13; if (q < 0) continue; const a = clamp(1.5 - q) * fade; c.globalAlpha = clamp(a); heart(c, hx + (hash(i + 3) - .5) * 420 + Math.sin(q * 4 + i) * 20, hy - 60 - q * 230 + hash(i) * 120, (16 + hash(i * 7) * 20) * back(clamp(q / .2)), ['#ff5d7c', '#ff9fb4', '#ff7f6e'][i % 3], 5) }
    if (f.k === 'anger') { c.translate(hx + s * 150, hy - 128); c.scale(pop * (1 + Math.sin(t * 22) * .07), pop * (1 + Math.sin(t * 22) * .07)); for (const [w, col] of [[26, INK], [13, '#ff3e4e']]) { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; for (let i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2); c.beginPath(); c.moveTo(12, -42); c.quadraticCurveTo(13, -13, 42, -12); c.stroke(); c.restore() } } }
    if (f.k === 'sweat') { c.translate(hx - s * 148, hy - 88 + e * 46); c.scale(pop, pop); c.beginPath(); c.moveTo(0, -34); c.bezierCurveTo(30, 8, 22, 34, 0, 34); c.bezierCurveTo(-22, 34, -30, 8, 0, -34); c.fillStyle = '#9be0ff'; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.stroke() }
    if (f.k === 'question' || f.k === 'exclaim') { c.translate(hx + s * 40, hy - 205 - Math.sin(e * 8) * 6); c.scale(pop, pop); c.rotate(s * .12); txt(f.k === 'question' ? '?' : '!', 0, 0, 170, f.k === 'question' ? '#ffd23f' : '#ff5a5f', 26) }
    if (f.k === 'sparkle') for (let i = 0; i < 8; i++) { const a = i * TAU / 8 + .3, r = 210 + 40 * Math.sin(i * 5), k = Math.max(0, Math.sin(clamp(e * 1.5 - i * .06) * Math.PI)); if (k > .02) star(c, hx + Math.cos(a) * r, hy + Math.sin(a) * r * .8, 34 * k, '#fff2a8', 5, 4, .32) }
    if (f.k === 'steam') for (let i = 0; i < 8; i++) { const q = (e * 1.7 + i * .125) % 1, d = i % 2 ? 1 : -1; c.globalAlpha = (1 - q) * fade * .9; c.beginPath(); c.arc(hx + d * (150 + q * 130), hy - 60 - q * 90, 18 + q * 32, 0, TAU); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = INK; c.lineWidth = 5; c.stroke() }
    if (f.k === 'zzz') for (let i = 0; i < 3; i++) { const q = (e * .5 + i / 3) % 1; c.save(); c.globalAlpha = Math.sin(q * Math.PI); c.translate(hx + s * (110 + q * 90), hy - 90 - q * 190); c.rotate(Math.sin(q * 6) * .2); txt('z', 0, 0, 60 + q * 70, '#cfe4ff', 14); c.restore() }
    if (f.k === 'crumbs') for (let i = 0; i < 10; i++) { const q = e * 1.4 - (i % 5) * .06; if (q < 0) continue; c.fillStyle = '#ffd25e'; c.beginPath(); c.arc(hx + (hash(i) - .5) * 260 * (.3 + q), hy + 60 - 120 * q + 330 * q * q, 7, 0, TAU); c.fill(); c.strokeStyle = INK; c.lineWidth = 3; c.stroke() }
    c.restore()
  }
}
function drawCrab(t) { // a small scene-stealer; opt in with "crab": { "x", "from", "ice" }
  const k = crab.k, e = '#b95a55', f = '#f28b7d', w = Math.sin(t * 34) * k; c.save(); c.translate(crab.x, crab.y0 - Math.abs(w) * 5); c.lineCap = 'round'; c.strokeStyle = e
  for (const s of [-1, 1]) { c.lineWidth = 8; for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(s * 34, -16 + i * 6); c.lineTo(s * (66 + i * 3), -14 + i * 9 + w * (i % 2 ? 7 : -7)); c.lineTo(s * (72 - i * 4), 8 + i * 3); c.stroke() } const up = crab.ice ? -78 : -40 + Math.sin(t * 5 + s) * 5; c.lineWidth = 10; c.beginPath(); c.moveTo(s * 44, -30); c.quadraticCurveTo(s * 70, -46, s * (crab.ice ? 26 : 66), up); c.stroke(); c.beginPath(); c.ellipse(s * (crab.ice ? 26 : 68), up - 8, 17, 14, 0, 0, TAU); c.fillStyle = f; c.fill(); c.lineWidth = 5; c.stroke() }
  c.beginPath(); c.ellipse(0, -28, 54, 36, 0, 0, TAU); c.fillStyle = f; c.fill(); c.lineWidth = 6; c.stroke(); for (const s of [-1, 1]) { c.fillStyle = INK; c.beginPath(); c.arc(s * 17, -36, 6.5, 0, TAU); c.fill() } c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.arc(0, -28, 9, .3, Math.PI - .3); c.stroke()
  if (crab.ice) { c.translate(0, -112); c.scale(1.05, 1.05); drawProp(c, 'icecream', t) } c.restore()
}
function txt(s, x, y, size, fill, stroke = 18, align = 'center') { c.font = `${size}px ${FONT}`; c.textAlign = align; c.textBaseline = 'middle'; c.lineJoin = 'round'; if (stroke) { c.strokeStyle = INK; c.lineWidth = stroke; c.strokeText(s, x, y) } c.fillStyle = fill; c.fillText(s, x, y) }
function captions(t) {
  const b = beats[bi]; if (!b?.words || t < b.voiceStart - .1 || t > b.voiceStart + b.voiceDur + .2) return
  const lines = []; let cur = [], n = 0; for (const w of b.words) { if (cur.length && (n + w.w.length > 17 || cur.length >= 4)) { lines.push(cur); cur = []; n = 0 } cur.push(w); n += w.w.length + 1 } lines.push(cur)
  if (lines.length > 1 && lines.at(-1).length === 1 && lines.at(-2).length > 2) lines.at(-1).unshift(lines.at(-2).pop()) // no orphan words
  let li = 0; lines.forEach((l, i) => { if (t >= l[0].t) li = i }); const L = lines[li], col = b.who === 'lolo' ? '#ffa3ad' : '#c9ec94'
  let size = 92; c.font = `${size}px ${FONT}`; const sp = 24, wd = () => L.map(w => c.measureText(w.w).width); let ws = wd(), tot = ws.reduce((a, b) => a + b, 0) + sp * (L.length - 1); if (tot > 930) { size *= 930 / tot; c.font = `${size}px ${FONT}`; ws = wd(); tot = ws.reduce((a, b) => a + b, 0) + sp * (L.length - 1) }
  const p = back(clamp((t - Math.max(L[0].t, b.voiceStart) + .06) / .16)); c.save(); c.translate(W / 2, 1450); c.scale(.8 + .2 * p, .8 + .2 * p); let x = -tot / 2
  L.forEach((w, i) => { const nx = L[i + 1]?.t ?? (lines[li + 1]?.[0].t ?? 1e9), on = t >= w.t && t < nx, said = t >= w.t; c.save(); c.translate(x + ws[i] / 2, on ? -5 : 0); if (on) c.scale(1.07, 1.07); txt(w.w, 0, 0, size, on ? col : said ? '#fff' : '#f4e9e6', 24); c.restore(); x += ws[i] + sp }); c.restore()
}
function hook(t) { // on-screen premise for people watching muted
  if (!tl.hook) return; const T = tl.hookDur || 2.6; if (t > T) return; const o = clamp((T - t) / .2), p = back(clamp((t + .12) / .2)); const words = tl.hook.split(' '), rows = [[]]; c.font = `76px ${FONT}`
  const full = c.measureText(tl.hook).width, lim = full > 800 ? Math.max(full / Math.ceil(full / 800) * 1.12, 420) : 800
  for (const w of words) { if (rows.at(-1).length && c.measureText([...rows.at(-1), w].join(' ')).width > lim) rows.push([]); rows.at(-1).push(w) } const w = Math.max(...rows.map(r => c.measureText(r.join(' ')).width)) + 90, h = rows.length * 88 + 46
  c.save(); c.globalAlpha = o; c.translate(W / 2, 330); c.scale(p, p); c.rotate(-.018); c.beginPath(); c.roundRect(-w / 2, -h / 2 + 10, w, h, 34); c.fillStyle = INK; c.fill(); c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, 34); c.fillStyle = '#fffaf0'; c.fill(); c.strokeStyle = INK; c.lineWidth = 8; c.stroke(); rows.forEach((r, i) => txt(r.join(' '), 0, (i - (rows.length - 1) / 2) * 86 + 6, 76, INK, 0)); c.restore()
}
function card(t) { const f = fxs.find(f => f.k === 'card' && t >= f.t); if (!f) return; const e = t - f.t; c.fillStyle = f.color || '#ffcf6b'; c.fillRect(0, 0, W, H); c.save(); c.translate(W / 2, 930); for (let i = 0; i < 16; i++) { c.rotate(TAU / 16); c.fillStyle = 'rgba(255,255,255,.16)'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-150, -1500); c.lineTo(150, -1500); c.fill() } c.restore()
  c.save(); c.translate(W / 2, 760); c.scale(back(clamp(e / .22)), back(clamp(e / .22))); c.beginPath(); c.arc(0, 0, 170, 0, TAU); c.fillStyle = '#fffaf0'; c.fill(); c.strokeStyle = INK; c.lineWidth = 16; c.stroke(); c.lineCap = 'round'; for (const [l, sp, w] of [[78, 5, 17], [122, 60 * .4, 11]]) { c.save(); c.rotate(e * sp); c.lineWidth = w; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -l); c.stroke(); c.restore() } c.restore(); txt((f.text?.[tl.lang] ?? f.text) || '', W / 2, 1090, 118, '#fffaf0', 30) }

function draw(t) {
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; const S = SETS[set], b = beats[bi]
  const sh = Math.max(0, 1 - (t - shakeT) / .45) * shakeA * 26, dx = Math.sin(t * 91) * sh + Math.sin(t * .9) * 4, dy = Math.cos(t * 77) * sh + Math.cos(t * .7) * 4
  const z = cam.z * (1 + Math.max(0, 1 - (t - cutT) / .2) * .03); const bgHalf = W / 2 / z, cx = clamp(cam.x, -BX + bgHalf + 30, BX - bgHalf - 30)
  c.setTransform(z, 0, 0, z, W / 2 - cx * z + dx, 960 - cam.y * z + dy); const soft = z > 1.3
  c.drawImage(bgCanvas(set, t, soft), -BX, -BY, BGW, BGH)
  if (PLUSH && set !== 'beach') { c.fillStyle = S.night ? 'rgba(150,140,210,.25)' : 'rgba(255,248,238,.42)'; c.fillRect(-BX, -BY, BGW, BGH) } // quieter backgrounds
  const ray = fxs.find(f => f.k === 'rays' && t >= f.t); if (ray) { const [hx, hy] = headPos(ray.who); c.save(); c.globalAlpha = .92; c.fillStyle = ray.color || '#ff5a5f'; c.fillRect(-1500, -2000, 3000, 3200); c.translate(hx, hy); c.fillStyle = 'rgba(255,255,255,.22)'; for (let i = 0; i < 18; i++) { const a = i * TAU / 18 + Math.floor(t * 12) * .05; c.beginPath(); c.moveTo(Math.cos(a) * 170, Math.sin(a) * 170); c.lineTo(Math.cos(a - .09) * 2200, Math.sin(a - .09) * 2200); c.lineTo(Math.cos(a + .09) * 2200, Math.sin(a + .09) * 2200); c.fill() } c.restore() }
  const order = ['lolo', 'tuk'].filter(w => G[w].on); if (b.front && order.includes(b.front)) order.sort((p, q) => (p === b.front) - (q === b.front))
  const flash = t - cutT
  for (const w of order) { const g = G[w], dir = g.walk.k > .4 && g.walkDir ? g.walkDir : A[w].look < -.15 ? -1 : A[w].look > .15 ? 1 : w === 'lolo' ? 1 : -1, hp = t - g.hopT;
    if (PLUSH && set === 'cafe') { c.fillStyle = '#b77d62'; c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.roundRect(A[w].x - 16, A[w].y, 32, 90 - A[w].y, 6); c.fill(); c.stroke(); c.beginPath(); c.ellipse(A[w].x, A[w].y + 8, 130, 24, 0, 0, TAU); c.fillStyle = '#ff9f9f'; c.fill(); c.stroke() }
    (PLUSH ? drawPlush : drawActor)(c, w, A[w], FACES[g.face] || FACES.neutral, { t, talk: talkOf(w, t), blink: ray || g.face === 'furious' || g.face === 'shock' ? 0 : blinkAt(w, t), walk: g.walk, hold: g.hold, holdN: g.holdN, dir, hop: hp < .45 ? Math.abs(Math.sin(hp / .225 * Math.PI)) * 60 * (1 - hp) : 0, noShadow: g.sit || set === 'bedroom' || S.counter }) }
  if (crab) drawCrab(t)
  if (S.fg && !ray) S.fg(c, t, items, opt)
  drawFx(t)
  c.setTransform(1, 0, 0, 1, 0, 0); S.over?.(c, t)
  if (S.tint) { c.fillStyle = S.tint; c.fillRect(0, 0, W, H) }
  c.fillStyle = 'rgba(255,255,255,.5)'; if (!S.over) for (let i = 0; i < 14; i++) { c.globalAlpha = .12 + .2 * Math.abs(Math.sin(t * .8 + i)); c.beginPath(); c.arc((hash(i) * W + Math.sin(t * .4 + i) * 60 + W) % W, (hash(i + 40) * H - t * 22 * (1 + hash(i)) + 9 * H) % H, 3 + hash(i + 9) * 6, 0, TAU); c.fill() } c.globalAlpha = 1
  const vg = c.createRadialGradient(W / 2, 900, 620, W / 2, 960, 1250); vg.addColorStop(0, 'rgba(60,20,40,0)'); vg.addColorStop(1, 'rgba(60,20,40,.34)'); c.fillStyle = vg; c.fillRect(0, 0, W, H)
  card(t); captions(t); hook(t)
  const st = t - setT; if (st < .34) { const u = st / .34; for (const [k, col] of [[0, '#ff8f9c'], [1, '#9bcf8a'], [2, '#ffd98a']]) { const x = lerp(-W * .35 + k * 190, W * 1.25 + k * 190, ease(u)); c.fillStyle = col; c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 200, 0); c.lineTo(x + 20, H); c.lineTo(x - 180, H); c.fill() } }
}
// --- checks an episode must pass before a single frame is drawn ---
for (const [i, b] of beats.entries()) { const bad = m => { throw new Error(`beat ${i}: ${m}`) }
  if (b.set && !SETS[b.set]) bad(`unknown set "${b.set}"`); for (const w of ['lolo', 'tuk']) { const s = b[w]; if (!s || s === 'exit') continue; if (s.pose && !POSES[s.pose]) bad(`unknown pose "${s.pose}"`); if (s.face && !FACES[s.face]) bad(`unknown face "${s.face}"`); if (s.hold && !PROPS.includes(s.hold)) bad(`unknown prop "${s.hold}"`) } }
const frames = Math.round(dur * fps)
if (still) { const dir = process.argv[5]; mkdirSync(dir, { recursive: true }); const want = process.argv[4].split(',').map(Number); for (let i = 0; i < frames; i++) { const t = i / fps; step(t); for (const w of want) if (Math.round(w * fps) === i) { draw(t); writeFileSync(`${dir}/s_${w.toFixed(2)}.jpg`, cv.toBuffer('image/jpeg', 88)) } } }
else {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(fps), '-i', '-', '-i', a2, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a3], { stdio: ['pipe', 'inherit', 'inherit'] })
  const t0 = Date.now(); for (let i = 0; i < frames; i++) { step(i / fps); draw(i / fps); if (!ff.stdin.write(Buffer.from(cv.data()))) await once(ff.stdin, 'drain') } ff.stdin.end(); const [code] = await once(ff, 'close'); if (code) process.exit(code); console.log(`video: ${frames} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s -> ${a3}`)
}
