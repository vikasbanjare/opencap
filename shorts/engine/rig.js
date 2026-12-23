// Lolo (axolotl) and Tuk (turtle): original characters drawn from vectors, posed by numbers.
export const PLUSH = process.env.CAST === 'plush'
export const INK = PLUSH ? '#6b4a45' : '#4b2e39'
const TAU = Math.PI * 2, lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v))

// hand targets are relative to the shoulder; + x is outward, + y is down
export const POSES = {
  idle: { aL: [38, 92], aR: [38, 92] }, talk: { aL: [38, 92], aR: [88, 6], tilt: .04 }, hips: { aL: [6, 74], aR: [6, 74], elbow: 58, lean: -.03 },
  crossed: { aL: [-92, 46], aR: [-92, 34], elbow: 34, tilt: -.05, lean: -.04 }, point: { aL: [6, 74], aR: [128, -14], lean: .07, elbow: 10 },
  shrug: { aL: [98, -8], aR: [98, -8], elbow: 40, tilt: .1, headY: 10 }, cheer: { aL: [84, -128], aR: [84, -128], sq: 1.07 }, shy: { aL: [-66, 34], aR: [-66, 34], tilt: .13, headY: 8, elbow: 30 },
  think: { aL: [-60, 60], aR: [-44, -62], tilt: .09, elbow: 46 }, hold: { aL: [-64, 28], aR: [-64, 28], elbow: 34 }, phone: { aL: [30, 88], aR: [-30, -4], tilt: .08, headY: 8, elbow: 40 },
  give: { aL: [30, 88], aR: [130, 8], lean: .06, elbow: 14 }, reach: { aL: [120, 20], aR: [134, 4], lean: .15, elbow: 10 }, plead: { aL: [-76, -6], aR: [-76, -6], tilt: .1, headY: 14, sq: .95, elbow: 40 },
  facepalm: { aL: [34, 90], aR: [-34, -222], tilt: .1, headY: 10, elbow: 86 }, eat: { aL: [-60, 40], aR: [-72, -66], elbow: 44 }, slump: { aL: [30, 104], aR: [30, 104], sq: .92, headY: 26, tilt: .1 },
  hug: { aL: [104, 26], aR: [120, 30], lean: .16, tilt: .14, elbow: 26 }, scared: { aL: [-70, -56], aR: [-70, -56], sq: 1.06, lean: -.1, elbow: 34 }, stomp: { aL: [46, 74], aR: [46, 74], sq: .94, headY: 6, elbow: 30 },
  hands: { aL: [16, 84], aR: [62, 66], elbow: 12, tilt: .05 },
  sleep: { aL: [24, 96], aR: [24, 96], tilt: .2, headY: 26, sq: .96 }, twirl: { aL: [104, 24], aR: [104, 24], tilt: -.08, sq: 1.04 }, sip: { aL: [-66, -34], aR: [-66, -34], elbow: 42, headY: 4 },
}
// eye: dot | happy | closed | heart | squeeze | star | flat ; brow: angle(+ = angry), height ; mouth: curve(+ = smile), open
export const FACES = {
  neutral: { eye: 'dot', curve: .45, brow: 0, by: 0, gill: 1 }, happy: { eye: 'dot', curve: 1, by: -6, blush: 1, gill: 1.15 }, joy: { eye: 'happy', curve: 1, open: .45, by: -12, blush: 1, gill: 1.3 },
  love: { eye: 'heart', curve: 1, open: .3, blush: 1.4, gill: 1.35, by: -10 }, angry: { eye: 'dot', curve: -.7, brow: .5, by: 10, lid: .28, gill: 1.7 }, furious: { eye: 'dot', curve: -1, brow: .75, by: 14, lid: .36, open: .12, red: 1, gill: 2.2, size: 1.08 },
  pout: { eye: 'dot', curve: -.5, brow: .3, by: 6, lid: .2, puff: 1, blush: .8, gill: 1.4 }, sad: { eye: 'dot', curve: -.8, brow: -.5, by: -4, size: 1.1, shine: 1, gill: .35 }, cry: { eye: 'squeeze', curve: -1, open: .5, brow: -.6, tears: 1, gill: .3 },
  shock: { eye: 'dot', curve: 0, open: .6, round: 1, by: -26, size: 1.32, gill: 2 }, scared: { eye: 'dot', curve: -.5, brow: -.5, by: -14, size: 1.2, wobble: 1, gill: 1.5 }, smug: { eye: 'dot', curve: .8, brow: .12, by: -4, lid: .42, side: 1, gill: 1.1 },
  sleepy: { eye: 'dot', curve: .1, by: -4, lid: .55, gill: .6 }, sleep: { eye: 'closed', curve: .3, open: .12, round: 1, gill: .4 }, deadpan: { eye: 'dot', curve: 0, lid: .4, brow: 0, by: 2, gill: .8 },
  chew: { eye: 'happy', curve: .8, chew: 1, puff: 1, blush: 1, gill: 1.2 }, suspicious: { eye: 'dot', curve: -.15, lid: .5, brow: .25, by: 8, gill: 1.3 }, wow: { eye: 'star', curve: 1, open: .5, by: -18, blush: 1, gill: 1.5 },
  soft: { eye: 'dot', curve: .7, brow: -.2, by: -4, size: 1.12, shine: 1, blush: 1.2, gill: .95 }, shut: { eye: 'closed', curve: .6, blush: 1, gill: 1 },
}
const PAL = {
  lolo: { skin: '#ffb9bd', shade: '#f2929f', light: '#ffd8d6', belly: '#fff0e2', gill: '#ee5f78', gill2: '#ff93a2', cheek: '#ff7488' },
  tuk: { skin: '#b5d98c', shade: '#8cba6b', light: '#d3ecb0', belly: '#fdf0c4', shell: '#4f9a94', shell2: '#3a7b7c', shellL: '#7fc4b6', rim: '#f3d48a', cheek: '#f79a83' },
}
export const blankActor = () => ({ x: 0, y: 0, lean: 0, sq: 1, tilt: 0, headY: 0, elbow: 24, aLx: 38, aLy: 92, aRx: 38, aRy: 92, look: 0, lookY: 0, sit: 0, shell: 0, brow: 0, by: 0, curve: .4, open: 0, round: 0, lid: 0, size: 1, blush: 0, puff: 0, red: 0, gill: 1, shine: 0, alpha: 1 })

const ell = (c, x, y, rx, ry, r = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), r, 0, TAU) }
function paint(c, path, fill, lw = 8, shade) { // fill, inner shading clipped to the shape, outline
  path(); c.fillStyle = fill; c.fill()
  if (shade) { c.save(); path(); c.clip(); shade(); c.restore() }
  path(); c.strokeStyle = INK; c.lineWidth = lw; c.lineJoin = c.lineCap = 'round'; c.stroke()
}
function limb(c, x0, y0, cx, cy, x1, y1, w, fill) {
  const p = () => { c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(cx, cy, x1, y1) }
  c.lineCap = 'round'; p(); c.strokeStyle = INK; c.lineWidth = w + 15; c.stroke(); p(); c.strokeStyle = fill; c.lineWidth = w; c.stroke()
}
export function heart(c, x, y, s, fill, line = 6) {
  const p = () => { c.beginPath(); c.moveTo(x, y + s * .9); c.bezierCurveTo(x - s * 1.5, y - s * .2, x - s * .75, y - s * 1.2, x, y - s * .35); c.bezierCurveTo(x + s * .75, y - s * 1.2, x + s * 1.5, y - s * .2, x, y + s * .9) }
  p(); c.fillStyle = fill; c.fill(); if (line) { c.strokeStyle = INK; c.lineWidth = line; c.lineJoin = 'round'; c.stroke() }
}
export function star(c, x, y, s, fill, line = 5, n = 5, inner = .48) {
  c.beginPath(); for (let i = 0; i < n * 2; i++) { const a = -Math.PI / 2 + i * Math.PI / n, r = i % 2 ? s * inner : s; c.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r) } c.closePath()
  c.fillStyle = fill; c.fill(); if (line) { c.strokeStyle = INK; c.lineWidth = line; c.lineJoin = 'round'; c.stroke() }
}

export function drawProp(c, name, t = 0, n = 1) { // drawn centred on the hand
  const box = (x, y, w, h, r, f, lw = 6) => { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = f; c.fill(); c.strokeStyle = INK; c.lineWidth = lw; c.lineJoin = 'round'; c.stroke() }
  const P = {
    phone() { box(-26, -48, 52, 88, 12, '#5a4a78'); c.fillStyle = '#bfe8ff'; c.beginPath(); c.roundRect(-18, -38, 36, 64, 6); c.fill() },
    fries() { const k = Math.round(9 * n); for (let i = 0; i < k; i++) { const x = -34 + i * 8.5; c.save(); c.translate(x, -28); c.rotate((i - 4) * .06); box(-6, -46 - (i * 37 % 26), 12, 70, 3, '#ffd25e', 5); c.restore() } c.beginPath(); c.moveTo(-46, -30); c.quadraticCurveTo(0, -6, 46, -30); c.lineTo(36, 44); c.lineTo(-36, 44); c.closePath(); c.fillStyle = '#ff6b6b'; c.fill(); c.strokeStyle = INK; c.lineWidth = 6; c.lineJoin = 'round'; c.stroke(); heart(c, 0, 14, 11, '#fff', 0) },
    fry() { box(-6, -34, 13, 56, 3, '#ffd25e', 5) },
    chai() { box(-30, -34, 60, 66, 12, '#fff6e6'); c.beginPath(); c.arc(38, 0, 15, -1.4, 1.4); c.stroke(); c.fillStyle = '#c98b54'; c.beginPath(); c.ellipse(0, -30, 24, 6, 0, 0, TAU); c.fill(); heart(c, 0, 4, 10, '#ff8a9a', 0); c.strokeStyle = 'rgba(255,255,255,.75)'; c.lineWidth = 7; for (const d of [-11, 11]) { c.beginPath(); for (let i = 0; i < 9; i++) c.lineTo(d + Math.sin(i * .8 + t * 4 + d) * 7, -48 - i * 7); c.stroke() } },
    choco() { box(-34, -50, 68, 92, 8, '#7b4a35'); c.strokeStyle = '#a06a4d'; c.lineWidth = 4; c.strokeRect(-22, -40, 19, 18); c.strokeRect(3, -40, 19, 18); box(-38, -12, 76, 56, 6, '#ff7f9c'); heart(c, 0, 14, 12, '#fff', 0) },
    remote() { box(-15, -50, 30, 90, 10, '#4d4a63'); c.fillStyle = '#ff6b6b'; ell(c, 0, -34, 6, 6); c.fill(); c.fillStyle = '#d8d6ea'; for (let i = 0; i < 6; i++) { ell(c, i % 2 ? 6 : -6, -14 + Math.floor(i / 2) * 15, 4, 4); c.fill() } },
    gift() { box(-44, -34, 88, 74, 6, '#8fd3e8'); box(-9, -34, 18, 74, 0, '#ff7f9c', 5); box(-50, -50, 100, 24, 6, '#a9e2f2'); for (const s of [-1, 1]) { c.save(); c.scale(s, 1); ell(c, 17, -62, 17, 11, -.4); c.fillStyle = '#ff7f9c'; c.fill(); c.lineWidth = 5; c.stroke(); c.restore() } },
    umbrella() { c.strokeStyle = INK; c.lineWidth = 12; c.beginPath(); c.moveTo(0, 30); c.lineTo(0, -330); c.stroke(); c.beginPath(); c.moveTo(-250, -300); c.bezierCurveTo(-220, -480, 220, -480, 250, -300); for (let i = 0; i < 5; i++) c.quadraticCurveTo(200 - i * 100, -340, 150 - i * 100, -300); c.closePath(); c.fillStyle = '#ffce5c'; c.fill(); c.lineWidth = 8; c.stroke() },
    spoon() { c.save(); c.rotate(.3); box(-5, -30, 10, 70, 5, '#dfe6ee', 5); ell(c, 0, -44, 16, 21); c.fillStyle = '#dfe6ee'; c.fill(); c.stroke(); c.restore() },
    icecream() { c.beginPath(); c.moveTo(-26, -20); c.lineTo(0, 50); c.lineTo(26, -20); c.closePath(); c.fillStyle = '#e9b26c'; c.fill(); c.strokeStyle = INK; c.lineWidth = 6; c.lineJoin = 'round'; c.stroke(); ell(c, 0, -40, 34, 32); c.fillStyle = '#ffc2d4'; c.fill(); c.stroke() },
    pillow() { c.beginPath(); c.moveTo(-70, -44); c.quadraticCurveTo(0, -30, 70, -44); c.quadraticCurveTo(58, 0, 70, 44); c.quadraticCurveTo(0, 32, -70, 44); c.quadraticCurveTo(-58, 0, -70, -44); c.fillStyle = '#ffe3a8'; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.lineJoin = 'round'; c.stroke() },
    bag() { c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.arc(0, -24, 24, Math.PI, 0); c.stroke(); box(-42, -24, 84, 84, 10, '#c79bea'); heart(c, 0, 18, 13, '#fff', 0) },
    note() { c.save(); c.rotate(-.1); box(-40, -46, 80, 88, 4, '#fff8dc'); c.strokeStyle = '#d9b991'; c.lineWidth = 4; for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(-26, -24 + i * 18); c.lineTo(26, -24 + i * 18); c.stroke() } heart(c, 14, 28, 8, '#ff7488', 0); c.restore() },
    flower() { c.strokeStyle = '#5da05f'; c.lineWidth = 9; c.beginPath(); c.moveTo(0, 46); c.quadraticCurveTo(8, 0, 0, -40); c.stroke(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6; ell(c, Math.cos(a) * 20, -46 + Math.sin(a) * 20, 15, 15); c.fillStyle = '#ff9db5'; c.fill(); c.strokeStyle = INK; c.lineWidth = 4; c.stroke() } ell(c, 0, -46, 13, 13); c.fillStyle = '#ffd25e'; c.fill(); c.stroke() },
  }
  P[name]?.()
}
export const PROPS = ['phone', 'fries', 'fry', 'chai', 'choco', 'remote', 'gift', 'umbrella', 'spoon', 'icecream', 'pillow', 'bag', 'note', 'flower']

function gills(c, s, a, t, col, phase) { // three feathery fronds; they lift and spread with emotion
  for (let i = 0; i < 3; i++) {
    const wave = Math.sin(t * 2.6 + i * .9 + phase) * .05 + (a.gill > 1.6 ? Math.sin(t * 46 + i * 2) * .035 : 0)
    const ang = lerp(.75, -.62, clamp(a.gill / 2)) + (i - 1) * lerp(.34, .62, clamp(a.gill / 2)) + wave, L = [108, 122, 96][i] * (.86 + .14 * a.gill)
    c.save(); c.scale(s, 1); c.translate(150, -10 + (i - 1) * 40); c.rotate(ang)
    const droop = (1.2 - a.gill) * 34
    const spine = u => [u * L, droop * u * u - Math.sin(u * 2.4) * 10]
    const f = () => { c.beginPath(); c.moveTo(-14, -17); for (let k = 0; k < 4; k++) { const [x0, y0] = spine(k / 4), [x1, y1] = spine((k + 1) / 4), w = 27 - k * 4; c.quadraticCurveTo((x0 + x1) / 2 + 4, (y0 + y1) / 2 - w - 14, x1, y1 - w * .5) } const [ex, ey] = spine(1.1); c.quadraticCurveTo(ex + 16, ey, spine(1)[0], spine(1)[1] + 8); for (let k = 3; k >= 0; k--) { const [x0, y0] = spine(k / 4), [x1, y1] = spine((k + 1) / 4), w = 27 - k * 4; c.quadraticCurveTo((x0 + x1) / 2 + 4, (y0 + y1) / 2 + w + 14, x0, y0 + w * .5) } c.closePath() }
    paint(c, f, a.red > .3 ? '#e8334f' : col.gill, 7, () => { c.strokeStyle = col.gill2; c.lineWidth = 15; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, 0); for (let k = 1; k < 5; k++) c.lineTo(...spine(k / 5)); c.stroke() })
    c.restore()
  }
}
function shellBack(c, col) {
  paint(c, () => ell(c, 0, -178, 186, 172), col.shell, 9, () => {
    c.fillStyle = col.shell2; ell(c, 30, -120, 190, 150); c.fill(); c.fillStyle = col.shell; ell(c, -6, -196, 176, 156); c.fill()
    c.strokeStyle = col.shell2; c.lineWidth = 9; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 105, -300); c.lineTo(s * 142, -225); c.lineTo(s * 128, -140); c.lineTo(s * 160, -70); c.moveTo(s * 142, -225); c.lineTo(s * 200, -240); c.moveTo(s * 128, -140); c.lineTo(s * 200, -130); c.stroke() }
  })
  c.beginPath(); c.ellipse(0, -178, 172, 158, 0, .15, Math.PI - .15); c.strokeStyle = col.rim; c.lineWidth = 13; c.stroke()
}

export function face(c, who, a, f, t, talk, blink, col) {
  const lx = a.look * 46, ly = a.lookY * 24, E = col.E ? col.E : who === 'lolo' ? { dx: 92, y: 6, rx: 21, ry: 27 } : { dx: 74, y: -8, rx: 21, ry: 28 }
  for (const s of [-1, 1]) { // cheeks
    c.globalAlpha = clamp(.45 + a.blush * .4); c.fillStyle = col.cheek; ell(c, lx * 1.1 + s * (E.dx + 28), E.y + 46, 30 * (1 - s * a.look * .2), 18); c.fill(); c.globalAlpha = 1
    if (a.puff > .05) { c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.arc(lx + s * (E.dx + 14), E.y + 58, 28 * a.puff, s > 0 ? -.9 : Math.PI - .5, s > 0 ? .5 : Math.PI + .9); c.stroke() }
  }
  for (const s of [-1, 1]) {
    const ex = lx * 1.25 + s * E.dx * (1 - Math.abs(a.look) * .1), ey = E.y + ly, far = 1 - s * -a.look * .0 - (s * a.look > 0 ? a.look * s * .12 : 0), z = a.size
    c.save(); c.translate(ex, ey); c.scale(far, 1); c.lineCap = 'round'; c.strokeStyle = INK; c.fillStyle = INK
    const kind = blink > .5 && (f.eye === 'dot' || f.eye === 'star') ? 'closed' : f.eye
    if (kind === 'happy') { c.lineWidth = 11; c.beginPath(); c.arc(0, 12, 25, Math.PI * 1.12, Math.PI * 1.88); c.stroke() }
    else if (kind === 'closed') { c.lineWidth = 10; c.beginPath(); c.arc(0, -8, 25, Math.PI * .15, Math.PI * .85); c.stroke() }
    else if (kind === 'squeeze') { c.lineWidth = 11; c.beginPath(); c.moveTo(-s * -20, -16); c.lineTo(-s * 14, 2); c.lineTo(s * 20, 18); c.stroke() }
    else if (kind === 'heart') heart(c, 0, 2, 27 + Math.sin(t * 9) * 3, '#ff3f66', 6)
    else if (kind === 'star') star(c, 0, 0, 36, '#ffd23f', 6)
    else {
      const wob = f.wobble ? Math.sin(t * 40 + s) * 2 : 0
      if (z > 1.25) { ell(c, 0, 0, E.rx * z * 1.35, E.ry * z * 1.2); c.fillStyle = '#fff'; c.fill(); c.lineWidth = 7; c.stroke(); c.fillStyle = INK; ell(c, a.look * 6 + wob, 2, 13, 16); c.fill() }
      else {
        c.save(); if (a.lid > .02) { c.beginPath(); const top = -E.ry * z - 6 + a.lid * E.ry * z * 2; c.moveTo(-60, top + s * -a.brow * 26); c.lineTo(60, top + s * a.brow * -26 + 0); c.lineTo(60, 90); c.lineTo(-60, 90); c.closePath(); c.clip() }
        ell(c, wob, 0, E.rx * z, E.ry * z); c.fill(); c.fillStyle = '#fff'; ell(c, -7 * z + a.look * 5, -10 * z, 8.5 * z, 9.5 * z); c.fill(); ell(c, 8 * z, 11 * z, 4 * z, 4 * z); c.fill()
        if (a.shine > .3) { c.globalAlpha = a.shine; ell(c, 0, 17 * z, 13 * z, 6 * z); c.fill(); c.globalAlpha = 1 } c.restore()
        if (a.lid > .12) { const top = -E.ry * z - 6 + a.lid * E.ry * z * 2; c.lineWidth = 9; c.beginPath(); c.moveTo(-26, top + s * -a.brow * 12); c.lineTo(26, top + s * a.brow * -12); c.stroke() }
      }
    }
    // brow: positive angle dips toward the nose
    c.lineWidth = 10; c.strokeStyle = INK; const by = -50 + a.by - (z - 1) * 34
    if (Math.abs(a.brow) > .06 || Math.abs(a.by) > 5) { c.beginPath(); c.moveTo(-s * 20, by + a.brow * 26); c.quadraticCurveTo(0, by - 6, s * 20, by - a.brow * 26); c.stroke() }
    c.restore()
  }
  if (f.tears) for (const s of [-1, 1]) for (let i = 0; i < 2; i++) { const u = (t * 1.6 + i * .5) % 1; c.fillStyle = '#8fd8ff'; c.strokeStyle = INK; c.lineWidth = 4; ell(c, lx + s * (E.dx + 10 + u * 34), E.y + 22 + u * 90, 10, 14); c.globalAlpha = 1 - u * u; c.fill(); c.stroke(); c.globalAlpha = 1 }
  if (col.noMouth) return
  // mouth
  const mx = lx * 1.35 + (f.side ? 16 : 0), my = E.y + (who === 'lolo' ? 46 : 48) + ly, chew = f.chew ? Math.abs(Math.sin(t * 13)) * .35 : 0
  const op = Math.max(a.open * (talk.on ? .3 : 1), talk.v, chew), w = (who === 'lolo' ? 36 : 30) * (1 - .3 * a.round) * (talk.on ? .82 + talk.w * .4 : 1)
  c.strokeStyle = INK; c.lineCap = c.lineJoin = 'round'; c.lineWidth = 8
  if (op > .08) {
    const h = 58 * op, cv = a.curve * 12
    const p = () => { c.beginPath(); if (a.round > .5) c.ellipse(mx, my + h * .4, w * .7, h * .62, 0, 0, TAU); else { c.moveTo(mx - w, my - cv * .7); c.quadraticCurveTo(mx, my + cv * .5 - (a.curve < 0 ? h * .5 : 0), mx + w, my - cv * .7); c.bezierCurveTo(mx + w * .95, my + h * 1.05, mx - w * .95, my + h * 1.05, mx - w, my - cv * .7); c.closePath() } }
    paint(c, p, '#8c2f45', 8, () => { c.fillStyle = '#ff8fa0'; ell(c, mx, my + h * .95, w * .7, h * .42); c.fill() })
  } else { c.beginPath(); c.moveTo(mx - w * .72, my - a.curve * 9); c.bezierCurveTo(mx - w * .3, my + a.curve * 15, mx + w * .3, my + a.curve * 15, mx + w * .72, my - a.curve * 9); c.stroke() }
}

export function drawActor(c, who, a, f, st) { // st: t, talk, blink, walk, hold, holdN, flip
  const col = PAL[who], { t, talk, blink } = st, breathe = Math.sin(t * 2.4 + (who === 'tuk' ? 1.3 : 0)) * .012
  const walk = st.walk, bob = Math.abs(Math.sin(walk.p)) * 20 * walk.k + Math.max(0, st.hop || 0)
  const seat = a.sit, K = who === 'tuk' ? 1.1 : 1
  c.save(); c.translate(a.x, a.y)
  if (!st.noShadow) { c.fillStyle = 'rgba(70,40,60,.2)'; ell(c, 0, 4, 150 * K * (1 - bob / 240), 24); c.fill() }
  c.translate(0, -bob); c.scale(K * (2 - a.sq - breathe) ** 1, K * (a.sq + breathe)); c.rotate(a.lean * st.dir + Math.sin(walk.p) * .035 * walk.k)
  const sh = a.shell, headLift = sh * 210
  if (who === 'lolo') { // tail
    c.save(); c.translate(-st.dir * 62, -96); c.scale(-st.dir, 1); c.rotate(Math.sin(t * 3) * .1 - (a.gill - 1) * .12)
    paint(c, () => { c.beginPath(); c.moveTo(0, -34); c.bezierCurveTo(60, -58, 104, -96, 124, -66); c.bezierCurveTo(142, -26, 88, 40, 0, 38); c.closePath() }, col.gill2, 8, () => { c.fillStyle = col.skin; ell(c, 14, 4, 74, 24, -.35); c.fill() }); c.restore()
  } else shellBack(c, col)
  // legs
  if (sh < .7) for (const s of [-1, 1]) {
    const sw = Math.sin(walk.p + (s > 0 ? 0 : Math.PI)), fx = s * 48 + sw * 26 * walk.k * st.dir, up = Math.max(0, Math.cos(walk.p + (s > 0 ? 0 : Math.PI))) * 24 * walk.k
    if (seat > .5) paint(c, () => ell(c, s * 62, -14, 42, 36), col.skin, 8, () => { c.fillStyle = col.light; ell(c, s * 62, -10, 22, 18); c.fill() })
    else { c.save(); c.translate(0, -sh * 40); paint(c, () => { c.beginPath(); c.roundRect(fx - 33, -76 - up, 66, 78, [20, 20, 28, 28]) }, col.skin, 8, () => { c.fillStyle = col.shade; c.fillRect(fx - 40, -90 - up, 90, 34) }); c.restore() }
  }
  // body
  const bw = who === 'lolo' ? 98 : 112
  paint(c, () => { c.beginPath(); c.moveTo(-bw * .62, -300); c.bezierCurveTo(-bw * 1.05, -220, -bw * 1.25, -40, -bw * .5, -34); c.lineTo(bw * .5, -34); c.bezierCurveTo(bw * 1.25, -40, bw * 1.05, -220, bw * .62, -300); c.closePath() }, col.skin, 8, () => {
    c.fillStyle = col.shade; ell(c, 0, -20, bw * 1.3, 52); c.fill(); c.fillStyle = col.shade; ell(c, 0, -300, bw, 44); c.fill()
    c.fillStyle = col.belly; ell(c, a.look * 14, -138, bw * .66, 96); c.fill()
    if (who === 'tuk') { c.strokeStyle = '#e5cd8d'; c.lineWidth = 6; for (const y of [-178, -132, -88]) { c.beginPath(); c.moveTo(-80, y - 6); c.quadraticCurveTo(a.look * 14, y + 8, 80, y - 6); c.stroke() } }
  })
  const arm = s => { // s: screen side
    const near = s === st.dir, hx = near ? a.aRx : a.aLx, hy = near ? a.aRy : a.aLy, sx = s * (bw * .72), sy = -238, X = sx + s * hx, Y = sy + hy - sh * 0
    const mx = (sx + X) / 2 + s * a.elbow, my = (sy + Y) / 2 + 20
    limb(c, sx, sy, mx, my, X, Y, 40, col.skin)
    if (near && st.hold) { c.save(); c.translate(X, Y - 26); c.rotate(st.hold === 'umbrella' ? 0 : s * .1); c.scale(1.18, 1.18); drawProp(c, st.hold, t, st.holdN); c.restore(); ell(c, X, Y + 2, 25, 21); c.fillStyle = col.skin; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.stroke() }
  }
  const armsUp = a.aRy < -40 || a.aLy < -40
  if (sh < .55 && !armsUp) { arm(-st.dir); arm(st.dir) }
  // head
  if (sh < .93) {
    c.save(); c.translate(a.look * 10, (who === 'lolo' ? -398 : -420) + a.headY + headLift - talk.v * 9); c.rotate(a.tilt * st.dir + Math.sin(t * 1.7) * .012); c.scale(1 - sh * .3, 1 - sh * .3)
    if (who === 'lolo') { gills(c, -1, a, t, col, 0); gills(c, 1, a, t, col, 1.2) }
    else { // sprout: a mood antenna
      const up = clamp(a.gill / 2), sw = Math.sin(t * 3.1) * .09
      c.save(); c.translate(a.look * 18, -132); c.rotate(sw + (1 - up * 2 > 0 ? (1 - up * 2) * .9 : 0)); c.strokeStyle = INK; c.lineCap = 'round'; c.lineWidth = 19; c.beginPath(); c.moveTo(0, 14); c.lineTo(0, -28 - up * 22); c.stroke(); c.strokeStyle = '#6fae54'; c.lineWidth = 8; c.stroke()
      for (const s of [-1, 1]) { c.save(); c.translate(0, -28 - up * 22); c.scale(s, 1); c.rotate(lerp(.75, -.75, up)); paint(c, () => { c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(14, -34, 62, -32, 70, -4); c.bezierCurveTo(52, 20, 18, 18, 0, 0); c.closePath() }, '#7cc65c', 6, () => { c.strokeStyle = '#a9e07f'; c.lineWidth = 7; c.beginPath(); c.moveTo(8, -3); c.lineTo(52, -6); c.stroke() }); c.restore() } c.restore()
    }
    const H = who === 'lolo' ? [186, 138] : [164, 142], base = a.red > .3 ? '#ff9a9a' : col.skin
    const hp = () => { c.beginPath(); const [w, h] = H, j = who === 'lolo' ? 1.0 : .97; c.moveTo(0, -h); c.bezierCurveTo(w * .78, -h, w * j, -h * .42, w, h * .1); c.bezierCurveTo(w, h * .78, w * .55, h, 0, h); c.bezierCurveTo(-w * .55, h, -w, h * .78, -w, h * .1); c.bezierCurveTo(-w * j, -h * .42, -w * .78, -h, 0, -h); c.closePath() }
    paint(c, hp, col.shade, 9, () => {
      c.fillStyle = base; ell(c, -8, -14, H[0] * 1.0, H[1] * .98); c.fill()
      const g = c.createRadialGradient(-60, -80, 10, -60, -80, 190); g.addColorStop(0, col.light); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(-220, -180, 440, 360)
      if (who === 'tuk') { c.fillStyle = col.shade; for (const [x, y, r] of [[-104, -78, 13], [-82, -104, 8], [108, -74, 11]]) { ell(c, x + a.look * 20, y, r, r * .8); c.fill() } }
    })
    if (who === 'lolo') { c.save(); c.translate(98 * -st.dir + a.look * 12, -112); c.rotate(-.2 * st.dir); for (let i = 0; i < 6; i++) { const q = i * TAU / 6 + .2; ell(c, Math.cos(q) * 19, Math.sin(q) * 19, 14, 14); c.fillStyle = '#fffdf6'; c.fill(); c.strokeStyle = INK; c.lineWidth = 5; c.stroke() } for (let i = 0; i < 6; i++) { const q = i * TAU / 6 + .2; ell(c, Math.cos(q) * 16, Math.sin(q) * 16, 12, 12); c.fillStyle = '#fffdf6'; c.fill() } ell(c, 0, 0, 11, 11); c.fillStyle = '#ffcb45'; c.fill(); c.lineWidth = 5; c.stroke(); c.restore() }
    face(c, who, a, f, t, talk, blink, col); c.restore()
  }
  if (sh < .55 && armsUp) { arm(-st.dir); arm(st.dir) }
  if (who === 'tuk' && sh > .25) { // the hide: shell closes over him, only eyes show in the dark
    const u = clamp((sh - .25) / .6), g = 1 - (1 - u) * (1 - u); c.save(); c.translate(0, 6); c.scale(.7 + .3 * g + .06 * Math.sin(u * Math.PI), g); c.translate(0, 0)
    paint(c, () => { c.beginPath(); c.moveTo(-200, -26); c.bezierCurveTo(-214, -250, -120, -356, 0, -356); c.bezierCurveTo(120, -356, 214, -250, 200, -26); c.quadraticCurveTo(0, 14, -200, -26); c.closePath() }, col.shell, 10, () => {
      c.fillStyle = col.shell2; ell(c, 40, -10, 240, 90); c.fill(); c.strokeStyle = col.shell2; c.lineWidth = 11; c.lineJoin = 'round'; c.beginPath(); c.moveTo(-52, -330); c.lineTo(-86, -262); c.lineTo(-48, -206); c.lineTo(48, -206); c.lineTo(86, -262); c.lineTo(52, -330); c.moveTo(-86, -262); c.lineTo(-190, -236); c.moveTo(86, -262); c.lineTo(190, -236); c.stroke()
      const gg = c.createRadialGradient(-80, -290, 10, -80, -290, 170); gg.addColorStop(0, col.shellL); gg.addColorStop(1, 'rgba(127,196,182,0)'); c.fillStyle = gg; c.fillRect(-220, -380, 440, 380)
    })
    c.strokeStyle = col.rim; c.lineWidth = 15; c.beginPath(); c.moveTo(-190, -34); c.quadraticCurveTo(0, 4, 190, -34); c.stroke()
    paint(c, () => ell(c, 0, -112, 108, 66), '#33262f', 9)
    if (blink < .5) for (const s of [-1, 1]) { const ex = s * 36 + a.look * 14; c.fillStyle = '#fff'; ell(c, ex, -114, 19, 23); c.fill(); c.fillStyle = INK; ell(c, ex + a.look * 8, -112, 9, 12); c.fill() }
    if (talk.v > .08) { c.fillStyle = '#ff8fa0'; ell(c, a.look * 14, -76, 14, 14 * talk.v + 3); c.fill() }
    if (st.hold && u > .9) { const hx = st.dir * 170; limb(c, st.dir * 70, -90, st.dir * 120, -70, hx, -100, 38, col.skin); c.save(); c.translate(hx + st.dir * 8, -128); c.scale(1.18, 1.18); drawProp(c, st.hold, t, st.holdN); c.restore(); ell(c, hx, -98, 25, 21); c.fillStyle = col.skin; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.stroke() }
    c.restore()
  }
  c.restore()
}
