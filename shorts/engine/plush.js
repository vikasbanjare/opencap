// Pihu (duckling) and Golu (seal): original plush-style pair. Same pose/face numbers as rig.js.
import { INK, face, drawProp } from './rig.js'
const TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), h = n => { const s = Math.sin(n * 91.7) * 4375.85; return s - Math.floor(s) }
const P = {
  lolo: { skin: '#ffe07a', edge: '#d9a63c', shade: '#f7c654', light: '#fff3b8', limb: '#ffd65f', cheek: '#ff9d86', foot: '#ff9f55', W: 158, H: 372, fy: -238, sx: 128, sy: -168, E: { dx: 60, y: 0, rx: 14, ry: 17 }, noMouth: true, bow: '#7fc8e8' },
  tuk: { skin: '#c3d6e6', edge: '#7f9bb5', shade: '#a4bed4', light: '#eaf4fb', limb: '#b2cadd', cheek: '#ffa9a0', W: 200, H: 520, fy: -372, sx: 158, sy: -238, E: { dx: 74, y: 0, rx: 15, ry: 18 }, noMouth: true, bow: '#f08a80' },
}
const ell = (c, x, y, rx, ry, r = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), r, 0, TAU) }
export function drawPlush(c, who, a, f, st) {
  const p = P[who], { t, talk, blink, walk } = st, duck = who === 'lolo', br = Math.sin(t * 2.1 + (duck ? 0 : 1.4)) * .016
  const fill = (path, col, lw = 6, edge = p.edge) => { path(); c.fillStyle = col; c.fill(); c.strokeStyle = edge; c.lineWidth = lw; c.lineJoin = c.lineCap = 'round'; c.stroke() }
  const bob = Math.abs(Math.sin(walk.p)) * 24 * walk.k + Math.max(0, st.hop || 0), flat = a.shell, puff = Math.max(0, a.gill - 1.5) * .16
  c.save(); c.translate(a.x, a.y)
  if (!st.noShadow) { c.fillStyle = 'rgba(110,80,70,.16)'; ell(c, 0, 4, p.W * (1 + flat * .35), 24); c.fill() }
  c.translate(0, -bob); c.scale(2 - a.sq - br + flat * .42 + puff, a.sq + br - flat * .52 + puff * .4); c.rotate(a.lean * st.dir + Math.sin(walk.p) * .07 * walk.k)
  if (duck) { for (const s of [-1, 1]) fill(() => ell(c, s * 52 + Math.sin(walk.p + s) * 18 * walk.k, -8, 42, 17), p.foot, 6, '#cf7434'); fill(() => { c.beginPath(); c.moveTo(-st.dir * 120, -120); c.quadraticCurveTo(-st.dir * 205, -150, -st.dir * 200, -178); c.quadraticCurveTo(-st.dir * 160, -190, -st.dir * 110, -170) }, p.shade) }
  else { c.save(); c.translate(-st.dir * 150, -34); c.scale(-st.dir, 1); c.rotate(Math.sin(t * 2.4) * .1); for (const r of [-.5, .28]) fill(() => ell(c, 52, 0, 56, 22, r), p.limb); c.restore() }
  // one soft gumdrop: head and body are the same shape
  const [W, H] = [p.W, p.H], body = () => { c.beginPath(); c.moveTo(0, -H); c.bezierCurveTo(W * (duck ? .98 : .8), -H, W * (duck ? 1.02 : .84), -H * .56, W * .98, -H * .3); c.bezierCurveTo(W * 1.12, -H * .06, W * .8, 0, 0, 0); c.bezierCurveTo(-W * .8, 0, -W * 1.12, -H * .06, -W * .98, -H * .3); c.bezierCurveTo(-W * (duck ? 1.02 : .84), -H * .56, -W * (duck ? .98 : .8), -H, 0, -H); c.closePath() }
  body(); c.fillStyle = p.shade; c.fill(); c.save(); body(); c.clip()
  c.fillStyle = a.red > .3 ? '#ffb08e' : p.skin; ell(c, -10, -H * .56, W * 1.04, H * .54); c.fill()
  const g = c.createRadialGradient(-W * .35, -H * .82, 8, -W * .35, -H * .82, W * 1.2); g.addColorStop(0, p.light); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(-W * 1.3, -H - 9, W * 2.6, H + 18)
  c.fillStyle = p.light; c.globalAlpha = .75; ell(c, a.look * 14, -H * .17, W * .62, H * .2); c.fill()
  c.lineWidth = 3.4; c.lineCap = 'round'; for (let i = 0; i < 150; i++) { const x = (h(i) - .5) * 2.2 * W, y = -h(i + 500) * H, q = h(i + 900) * .8 - .4; c.globalAlpha = .34; c.strokeStyle = i % 2 ? p.light : p.shade; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + q * 12, y + 8, x + q * 20, y + 17); c.stroke() }
  c.globalAlpha = 1; c.restore(); body(); c.strokeStyle = p.edge; c.lineWidth = 6; c.stroke()
  const top = clamp(a.gill / 2)
  if (duck) for (const [r, l] of [[-.5, 44], [0, 58], [.5, 42]]) { c.save(); c.translate(0, -H + 6); c.rotate(r * (.6 + top) + (1 - top * 2 > 0 ? (1 - top * 2) * .9 : 0) + Math.sin(t * 3 + r) * .08); fill(() => ell(c, 0, -l * .5, 11, l * .55), p.skin); c.restore() }
  else { c.fillStyle = p.shade; for (const [x, y, r] of [[-70, -H + 44, 13], [-40, -H + 26, 8], [84, -H + 62, 10]]) { ell(c, x + a.look * 16, y, r, r * .75); c.fill() } }
  // neckwear keeps the two easy to tell apart in tiny thumbnails
  const ny = duck ? -148 : -262, nw = W * (duck ? 1.0 : .87)
  if (!duck) fill(() => { c.beginPath(); c.moveTo(-nw, ny - 12); c.quadraticCurveTo(0, ny + 44, nw, ny - 12); c.lineTo(nw + 3, ny + 22); c.quadraticCurveTo(0, ny + 84, -nw - 3, ny + 22); c.closePath() }, p.bow, 6, '#b95a55')
  else { for (const s of [-1, 1]) fill(() => { c.beginPath(); c.moveTo(0, ny); c.bezierCurveTo(s * 20, ny - 32, s * 56, ny - 30, s * 54, ny); c.bezierCurveTo(s * 56, ny + 30, s * 20, ny + 28, 0, ny); c.closePath() }, p.bow, 6, '#4b92b3'); fill(() => ell(c, 0, ny, 12, 13), p.bow, 6, '#4b92b3') }
  const arm = s => { const near = s === st.dir, hx = near ? a.aRx : a.aLx, hy = near ? a.aRy : a.aLy, x0 = s * p.sx, X = x0 + s * hx * .82, Y = p.sy + hy * .8, mx = (x0 + X) / 2 + s * a.elbow * .7, my = (p.sy + Y) / 2 + 14
    const path = () => { c.beginPath(); c.moveTo(x0, p.sy); c.quadraticCurveTo(mx, my, X, Y) }; c.lineCap = 'round'; path(); c.strokeStyle = p.edge; c.lineWidth = 58; c.stroke(); path(); c.strokeStyle = p.limb; c.lineWidth = 46; c.stroke()
    if (near && st.hold) { c.save(); c.translate(X, Y - 26); c.scale(1.18, 1.18); drawProp(c, st.hold, t, st.holdN); c.restore(); fill(() => ell(c, X, Y + 4, 25, 20), p.limb) } }
  const drawFace = () => {
    c.save(); c.translate(0, p.fy + a.headY - talk.v * 6); c.rotate(a.tilt * .6 * st.dir); face(c, who, a, f, t, talk, blink, p)
    const lx = a.look * 58, op = Math.max(a.open * (talk.on ? .3 : 1), talk.v, f.chew ? Math.abs(Math.sin(t * 13)) * .4 : 0)
    if (duck) { // beak: two soft halves that open with the voice
      const y = 34 + a.lookY * 20, cv = a.curve * 7, o = '#ffa14f', e = '#cf7434'
      if (op > .08) fill(() => ell(c, lx, y + 12 + op * 20, 25, 9 + op * 21), '#a8434a', 5, e), fill(() => ell(c, lx, y + 17 + op * 38, 23, 9), o, 5, e)
      fill(() => { c.beginPath(); c.moveTo(lx - 38, y + 4 - cv); c.bezierCurveTo(lx - 30, y - 22, lx + 30, y - 22, lx + 38, y + 4 - cv); c.bezierCurveTo(lx + 20, y + 19 + cv, lx - 20, y + 19 + cv, lx - 38, y + 4 - cv); c.closePath() }, o, 5, e)
    } else { const y = 30 + a.lookY * 20; fill(() => { c.beginPath(); c.ellipse(lx - 25, y + 14, 34, 25, 0, 0, TAU); c.ellipse(lx + 25, y + 14, 34, 25, 0, 0, TAU) }, p.light, 0, 'rgba(0,0,0,0)'); c.fillStyle = INK; ell(c, lx, y - 5, 17, 11); c.fill(); c.strokeStyle = INK; c.lineCap = 'round'; c.lineWidth = 6
      if (op > .08) fill(() => ell(c, lx, y + 27 + op * 12, 17, 7 + op * 20), '#a8434a', 6, INK); else { const cv = a.curve * 14; c.beginPath(); c.moveTo(lx - 24, y + 22 - cv * .3); c.quadraticCurveTo(lx - 12, y + 22 + cv, lx, y + 13); c.quadraticCurveTo(lx + 12, y + 22 + cv, lx + 24, y + 22 - cv * .3); c.stroke() }
      c.lineWidth = 4; c.strokeStyle = p.edge; for (const s of [-1, 1]) for (const q of [-5, 9]) { c.beginPath(); c.moveTo(lx + s * 52, y + 12 + q); c.lineTo(lx + s * 88, y + 8 + q * 1.9); c.stroke() } }
    c.restore() }
  drawFace(); if (flat < .5) { arm(-st.dir); arm(st.dir) } c.restore()
}
