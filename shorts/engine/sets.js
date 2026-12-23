// Locations. World units: x centre 0, floor y 0, up is negative. bg() sits behind the actors, fg() in front.
import { INK, drawProp, heart } from './rig.js'
const TAU = Math.PI * 2
const R = (c, x, y, w, h, r, f, lw = 7) => { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = f; c.fill(); if (lw) { c.strokeStyle = INK; c.lineWidth = lw; c.lineJoin = 'round'; c.stroke() } }
const O = (c, x, y, rx, ry, f, lw = 7) => { c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, TAU); c.fillStyle = f; c.fill(); if (lw) { c.strokeStyle = INK; c.lineWidth = lw; c.stroke() } }
const grad = (c, y0, y1, a, b) => { const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, a); g.addColorStop(1, b); return g }
const W = 1300
function room(c, wall0, wall1, floor0, floor1, trim, pattern) {
  c.fillStyle = grad(c, -1700, -60, wall0, wall1); c.fillRect(-W, -2000, 2 * W, 2000)
  pattern?.()
  c.fillStyle = grad(c, -60, 900, floor0, floor1); c.fillRect(-W, -60, 2 * W, 1200)
  c.strokeStyle = 'rgba(75,46,57,.13)'; c.lineWidth = 6
  for (let i = -9; i <= 9; i++) { c.beginPath(); c.moveTo(i * 130, -40); c.lineTo(i * 330, 1140); c.stroke() }
  R(c, -W, -86, 2 * W, 40, 0, trim, 6)
}
function windowPane(c, x, y, w, h, sky0, sky1, night) {
  R(c, x - 18, y - 18, w + 36, h + 36, 26, '#fff7ea'); c.save(); c.beginPath(); c.roundRect(x, y, w, h, 14); c.clip(); c.fillStyle = grad(c, y, y + h, sky0, sky1); c.fillRect(x, y, w, h)
  if (night) { O(c, x + w * .7, y + h * .28, 46, 46, '#fff3c4', 0); O(c, x + w * .7 + 20, y + h * .28 - 12, 38, 38, sky0, 0); c.fillStyle = '#fff'; for (let i = 0; i < 22; i++) { c.globalAlpha = .4 + (i % 3) * .3; c.beginPath(); c.arc(x + (i * 97 % w), y + (i * 61 % (h * .8)), 2 + i % 3, 0, TAU); c.fill() } c.globalAlpha = 1 }
  else { for (const [cx, cy, s] of [[.25, .3, 1], [.75, .5, .8]]) for (const [dx, dy, r] of [[-34, 6, 26], [0, -8, 36], [36, 6, 28]]) O(c, x + w * cx + dx * s, y + h * cy + dy * s, r * s, r * s * .85, 'rgba(255,255,255,.92)', 0) }
  for (let i = 0; i < 5; i++) O(c, x + i * w / 4, y + h + 10, w / 5.4, 54 + (i % 2) * 18, night ? '#36416f' : '#a7d39a', 0)
  c.restore(); c.strokeStyle = '#fff7ea'; c.lineWidth = 14; c.beginPath(); c.moveTo(x + w / 2, y); c.lineTo(x + w / 2, y + h); c.moveTo(x, y + h * .45); c.lineTo(x + w, y + h * .45); c.stroke(); c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.roundRect(x, y, w, h, 14); c.stroke()
}
function plant(c, x, y, s = 1) {
  c.save(); c.translate(x, y); c.scale(s, s)
  for (const [a, l] of [[-1, 150], [-.55, 200], [-.1, 230], [.35, 205], [.85, 160]]) { c.save(); c.translate(0, -90); c.rotate(a); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-46, -l * .5, -26, -l * .9, 0, -l); c.bezierCurveTo(26, -l * .9, 46, -l * .5, 0, 0); c.fillStyle = a < 0 ? '#79b77c' : '#92c98a'; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.stroke(); c.beginPath(); c.moveTo(0, -10); c.lineTo(0, -l * .8); c.lineWidth = 4; c.stroke(); c.restore() }
  c.beginPath(); c.moveTo(-62, -100); c.lineTo(62, -100); c.lineTo(46, 0); c.lineTo(-46, 0); c.closePath(); c.fillStyle = '#ef9a6a'; c.fill(); c.lineWidth = 7; c.lineJoin = 'round'; c.stroke(); R(c, -70, -120, 140, 34, 8, '#f8b086'); c.restore()
}
function frame(c, x, y, w, h, f, draw) { R(c, x, y, w, h, 10, '#c98a5b'); R(c, x + 16, y + 16, w - 32, h - 32, 4, f, 5); c.save(); c.translate(x + w / 2, y + h / 2); draw(); c.restore() }
const miniUs = c => { O(c, -26, 8, 26, 21, '#ffb9bd', 5); O(c, 26, 4, 24, 23, '#b5d98c', 5); for (const x of [-34, -18, 18, 34]) O(c, x, 6, 3.4, 4, INK, 0); heart(c, 0, -34, 10, '#ff5d7c', 0) }
function lamp(c, x, h, on = 1) { if (on) { const g = c.createRadialGradient(x, -h, 10, x, -h, 420); g.addColorStop(0, 'rgba(255,226,150,.55)'); g.addColorStop(1, 'rgba(255,226,150,0)'); c.fillStyle = g; c.fillRect(x - 420, -h - 420, 840, 840) } R(c, x - 7, -h, 14, h - 10, 4, '#8a6350', 6); O(c, x, -8, 60, 14, '#8a6350', 6); c.beginPath(); c.moveTo(x - 50, -h - 90); c.lineTo(x + 50, -h - 90); c.lineTo(x + 88, -h + 40); c.lineTo(x - 88, -h + 40); c.closePath(); c.fillStyle = on ? '#ffe39a' : '#d8c6a8'; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.lineJoin = 'round'; c.stroke() }
function skyline(c, night) { const cols = night ? ['#3c3f74', '#2e3261'] : ['#f3b7a5', '#e59b95']; for (let l = 0; l < 2; l++) for (let i = -6; i <= 6; i++) { const h = 330 + ((i * 7 + 60 + l * 5) % 5) * 95 - l * 130, x = i * 200 + l * 90; c.fillStyle = cols[l]; c.fillRect(x, -h, 180, h); c.fillStyle = night ? 'rgba(255,221,140,.8)' : 'rgba(255,240,210,.6)'; for (let a = 0; a < 3; a++) for (let b = 0; b < h / 90 - 1; b++) if ((a * 3 + b * 5 + i + l) % 3) c.fillRect(x + 26 + a * 48, -h + 34 + b * 82, 26, 36) } }
const bulbs = (c, t, y, n = 13) => { c.strokeStyle = INK; c.lineWidth = 5; for (let k = 0; k < 2; k++) { c.beginPath(); for (let i = 0; i <= n; i++) { const x = -900 + i * 1800 / n; c.lineTo(x, y + k * 130 + Math.sin(i / n * Math.PI * 3 + k * 2) * 40) } c.stroke(); for (let i = 0; i <= n; i++) { const x = -900 + i * 1800 / n, yy = y + k * 130 + Math.sin(i / n * Math.PI * 3 + k * 2) * 40 + 18; c.globalAlpha = .28 + .12 * Math.sin(t * 2 + i * 2 + k); O(c, x, yy, 46, 46, '#ffdf8a', 0); c.globalAlpha = 1; O(c, x, yy, 14, 17, ['#ffe08a', '#ffb3a0', '#b8ecd9'][(i + k) % 3], 5) } } }

export const SETS = {
  living: {
    tint: 'rgba(255,214,160,.10)',
    bg(c) {
      room(c, '#ffe3c8', '#ffd0bd', '#d99e74', '#b97a59', '#fff4e4', () => { c.fillStyle = 'rgba(255,255,255,.28)'; for (let y = 0; y < 14; y++) for (let x = -10; x < 11; x++) { c.beginPath(); c.arc(x * 130 + (y % 2) * 65, -1700 + y * 125, 11, 0, TAU); c.fill() } })
      windowPane(c, -180, -1130, 360, 400, '#8fd3f0', '#dff3e4'); for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 170, -1190); c.lineTo(s * 330, -1190); c.quadraticCurveTo(s * 290, -900, s * 340, -650); c.lineTo(s * 235, -650); c.quadraticCurveTo(s * 250, -960, s * 170, -1190); c.fillStyle = '#ff9f9f'; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.stroke() } R(c, -380, -1210, 760, 24, 12, '#b9805c')
      frame(c, -640, -960, 200, 170, '#fff6dc', () => miniUs(c)); frame(c, 450, -1000, 160, 210, '#cdeaf0', () => heart(c, 0, 6, 34, '#ff7f9c', 5))
      lamp(c, 590, 560); plant(c, -590, -20, 1.15)
      O(c, 0, 90, 620, 120, '#ffe9cf', 7); O(c, 0, 90, 500, 88, '#ffd3bf', 0)
      R(c, -450, -440, 900, 330, 70, '#6fb3b8'); R(c, -400, -215, 800, 130, 34, '#84c6c8'); c.beginPath(); c.moveTo(0, -210); c.lineTo(0, -92); c.stroke(); for (const s of [-1, 1]) R(c, s * 440 - 62, -330, 124, 270, 54, '#5fa2a9')
      R(c, -410, -60, 40, 44, 8, '#8a6350'); R(c, 370, -60, 40, 44, 8, '#8a6350')
      c.save(); c.translate(-330, -260); c.rotate(-.18); drawProp(c, 'pillow'); c.restore()
    },
  },
  kitchen: {
    tint: 'rgba(255,240,200,.08)', counter: -190,
    bg(c) {
      room(c, '#d9f0e4', '#c4e6da', '#e8cfae', '#cfae88', '#fffaf0', () => { c.strokeStyle = 'rgba(255,255,255,.6)'; c.lineWidth = 6; for (let y = 0; y < 12; y++) { c.beginPath(); c.moveTo(-W, -760 + y * 62); c.lineTo(W, -760 + y * 62); c.stroke(); for (let x = -12; x < 13; x++) { c.beginPath(); c.moveTo(x * 110 + (y % 2) * 55, -760 + y * 62); c.lineTo(x * 110 + (y % 2) * 55, -698 + y * 62); c.stroke() } } })
      windowPane(c, -150, -1180, 300, 330, '#9fdcf2', '#e6f6df')
      for (const x of [-640, 260]) { R(c, x, -1130, 370, 28, 6, '#c98a5b'); R(c, x, -920, 370, 28, 6, '#c98a5b'); ['#ff9f9f', '#ffd36e', '#9bd3c2', '#c9a7e8'].forEach((f, i) => { R(c, x + 24 + i * 84, -1130 - 74 - (i % 2) * 18, 62, 74 + (i % 2) * 18, 12, f); R(c, x + 28 + i * 84, -920 - 64, 54, 64, i % 2 ? 26 : 8, ['#fff6e6', '#8fd3e8', '#ffb9bd', '#b5d98c'][i]) }) }
      R(c, 420, -800, 300, 790, 34, '#ff9aa8'); c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.moveTo(420, -520); c.lineTo(720, -520); c.stroke(); R(c, 446, -490, 18, 130, 9, '#fff'); R(c, 446, -680, 18, 110, 9, '#fff'); R(c, 560, -470, 90, 74, 4, '#fff6dc', 5); c.save(); c.translate(605, -430); c.scale(.62, .62); miniUs(c); c.restore()
      R(c, -760, -330, 420, 320, 12, '#fff4e4'); R(c, -780, -356, 460, 36, 10, '#c98a5b'); R(c, -680, -400, 170, 48, 12, '#6e6a86'); O(c, -595, -420, 92, 20, '#8b87a6')
    },
    fg(c, t, items) { R(c, -W, -190, 2 * W, 60, 16, '#d99e6c'); R(c, -W, -134, 2 * W, 700, 0, '#fff1dc'); c.strokeStyle = 'rgba(75,46,57,.35)'; c.lineWidth = 6; for (let i = -4; i <= 4; i++) { c.beginPath(); c.roundRect(i * 300 - 130, -96, 260, 460, 18); c.stroke(); O(c, i * 300 + 92, 110, 12, 12, '#d99e6c', 5) } tableItems(c, t, items, -190) },
  },
  bedroom: {
    tint: 'rgba(40,40,110,.26)', night: true,
    bg(c) {
      room(c, '#6a6bb0', '#8a83c0', '#7c6aa0', '#5d4f86', '#b9b0e0', () => { c.fillStyle = 'rgba(255,255,255,.12)'; for (let i = 0; i < 60; i++) { const x = (i * 211) % 2200 - 1100, y = -1650 + (i * 137) % 1500; c.beginPath(); c.arc(x, y, 5 + i % 4 * 2, 0, TAU); c.fill() } })
      windowPane(c, -190, -1240, 380, 400, '#272d63', '#4a4f93', true); lamp(c, 590, 520); R(c, -700, -330, 190, 320, 14, '#a5789a'); O(c, -606, -360, 46, 46, '#ffd97a'); c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.moveTo(-606, -360); c.lineTo(-606, -388); c.moveTo(-606, -360); c.lineTo(-588, -352); c.stroke()
      R(c, -500, -640, 1000, 640, 90, '#c98a7a'); R(c, -440, -580, 880, 400, 60, '#dda08c', 5)
      for (const s of [-1, 1]) R(c, s * 225 - 190, -430, 380, 190, 70, '#fff3ea'); R(c, -480, -270, 960, 220, 30, '#fff')
    },
    fg(c, t, items, o) { // blanket: o.pull -1 = all hers (left), +1 = all his
      const p = (o.pull || 0) * 330, L = -500 + Math.max(0, p), Rr = 500 + Math.min(0, p), b = Math.sin(t * 2.2) * 5
      c.beginPath(); c.moveTo(L, -238 + b); c.bezierCurveTo(L + 120, -310 + b, L + 260, -300 + b, (L + Rr) / 2, -248); c.bezierCurveTo(Rr - 260, -300 - b, Rr - 120, -310 - b, Rr, -238); c.lineTo(Rr + 12, 80); for (let i = 0; i < 7; i++) c.quadraticCurveTo(Rr - (i + .5) * (Rr - L) / 7, 116, Rr - (i + 1) * (Rr - L) / 7, 80); c.closePath(); c.fillStyle = '#ff9fae'; c.fill(); c.save(); c.clip(); c.fillStyle = 'rgba(255,255,255,.4)'; for (let y = 0; y < 5; y++) for (let x = -5; x < 6; x++) heart(c, x * 120 + (y % 2) * 60 + p * .3, -170 + y * 70, 14, 'rgba(255,255,255,.55)', 0); c.fillStyle = '#ffe9e2'; c.fillRect(-600, -330, 1200, 96); c.restore(); c.strokeStyle = INK; c.lineWidth = 9; c.lineJoin = 'round'; c.stroke(); R(c, -530, 78, 1060, 90, 24, '#c98a7a')
    },
  },
  cafe: {
    tint: 'rgba(255,190,130,.13)', counter: -190,
    bg(c, t) {
      room(c, '#f6c9a4', '#f0a98d', '#a8694f', '#87503f', '#8a5846', () => { c.fillStyle = 'rgba(160,80,60,.13)'; for (let y = 0; y < 28; y++) for (let x = -9; x < 10; x++) { c.beginPath(); c.roundRect(x * 150 + (y % 2) * 75, -1700 + y * 60, 138, 50, 8); c.fill() } })
      R(c, -330, -1110, 660, 300, 20, '#3f5a57', 9); c.fillStyle = '#fff4dc'; c.strokeStyle = '#fff4dc'; c.lineWidth = 7; c.save(); c.translate(-190, -960); c.scale(1.5, 1.5); drawProp(c, 'chai'); c.restore(); heart(c, 0, -960, 34, '#ff9fae', 0); c.save(); c.translate(190, -950); c.scale(1.5, 1.5); drawProp(c, 'icecream'); c.restore()
      R(c, -760, -640, 330, 630, 12, '#8a5846'); for (let i = 0; i < 3; i++) { R(c, -740, -600 + i * 190, 290, 160, 8, '#6f4436', 5); ['#ffd36e', '#ff9f9f', '#9bd3c2'].forEach((f, k) => R(c, -716 + k * 88, -510 + i * 190, 66, 70, 30, f, 6)) } plant(c, 600, -20, 1.3); bulbs(c, t, -1330)
    }, live: true,
    fg(c, t, items) { O(c, 0, -160, 480, 62, '#fff4e4', 9); O(c, 0, -168, 440, 50, '#ffe3c8', 0); R(c, -34, -100, 68, 400, 8, '#8a5846', 8); tableItems(c, t, items, -176) },
  },
  street: {
    tint: 'rgba(90,130,170,.16)', live: true,
    bg(c, t) {
      c.fillStyle = grad(c, -1700, 0, '#7fa6bf', '#c7d9dc'); c.fillRect(-W, -2000, 2 * W, 2000); skyline(c, false)
      c.fillStyle = 'rgba(160,190,205,.45)'; c.fillRect(-W, -1200, 2 * W, 1200)
      R(c, -720, -720, 520, 700, 8, '#e5a18f', 8); R(c, -690, -430, 460, 410, 10, '#fff0d8'); for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(-740 + i * 94, -560); c.lineTo(-646 + i * 94, -560); c.lineTo(-646 + i * 94, -450); c.arc(-693 + i * 94, -450, 47, 0, Math.PI); c.closePath(); c.fillStyle = i % 2 ? '#fff6e6' : '#ff8a8a'; c.fill(); c.strokeStyle = INK; c.lineWidth = 7; c.stroke() } O(c, -460, -230, 90, 90, '#ffd36e', 6); c.save(); c.translate(-460, -220); c.scale(1.7, 1.7); drawProp(c, 'chai'); c.restore()
      R(c, 480, -930, 20, 930, 6, '#5a5470', 7); R(c, 420, -1010, 140, 100, 20, '#ffe9a6', 8)
      c.fillStyle = grad(c, -40, 900, '#8b93a8', '#6d758d'); c.fillRect(-W, -40, 2 * W, 1200); R(c, -W, -66, 2 * W, 40, 0, '#c9cfd8', 7); for (const [x, y, r] of [[-280, 130, 160], [330, 210, 190], [40, 380, 230]]) O(c, x, y, r, r * .17, 'rgba(205,228,240,.7)', 0)
      for (let i = 0; i < 9; i++) { const u = (t * 1.5 + i * .37) % 1, x = (i * 283) % 1300 - 650, y = 60 + (i * 97) % 380; c.strokeStyle = `rgba(255,255,255,${.8 * (1 - u)})`; c.lineWidth = 5; c.beginPath(); c.ellipse(x, y, 12 + u * 46, 3 + u * 9, 0, 0, TAU); c.stroke() }
    },
    over(c, t) { c.strokeStyle = 'rgba(235,246,255,.55)'; c.lineWidth = 5; c.lineCap = 'round'; for (let i = 0; i < 95; i++) { const sp = 1500 + (i % 5) * 220, y = ((t * sp + i * 173) % 2150) - 100, x = (i * 197) % 1250 - 60 - y * .1; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 7, y + 62); c.stroke() } },
  },
  beach: {
    live: true,
    bg(c, t) {
      c.fillStyle = grad(c, -1500, -330, '#bfe3ee', '#ffeeda'); c.fillRect(-W, -2000, 2 * W, 1700)
      O(c, 330, -640, 92, 92, '#ffd98f', 0)
      for (const [x, y, s] of [[-430, -1010, 1.2], [420, -1130, .9], [-40, -820, .7]]) for (const [dx, dy, q] of [[-70, 10, 44], [-14, -16, 62], [56, 6, 48], [0, 22, 70]]) O(c, x + dx * s + Math.sin(t * .2) * 8, y + dy * s, q * s * 1.2, q * s * .72, '#fffaf2', 0)
      c.fillStyle = '#8fcfcf'; c.fillRect(-W, -335, 2 * W, 260); c.fillStyle = '#a9dcd6'; c.fillRect(-W, -235, 2 * W, 160)
      O(c, -520, -335, 190, 46, '#9cc7a0', 0); c.fillStyle = '#8fcfcf'; c.fillRect(-W, -335, 1300, 50)
      c.save(); c.translate(-250 + Math.sin(t * .35) * 16, -345 + Math.sin(t * 1.6) * 3); c.fillStyle = '#fffaf2'; c.beginPath(); c.moveTo(4, -112); c.lineTo(4, -14); c.lineTo(66, -14); c.closePath(); c.fill(); c.fillStyle = '#c9a7e8'; c.beginPath(); c.moveTo(-6, -92); c.lineTo(-6, -14); c.lineTo(-44, -14); c.closePath(); c.fill(); c.fillStyle = '#b77d62'; c.beginPath(); c.moveTo(-56, -6); c.lineTo(72, -6); c.lineTo(48, 20); c.lineTo(-34, 20); c.closePath(); c.fill(); c.restore()
      c.fillStyle = '#f7e3bd'; c.fillRect(-W, -84, 2 * W, 1300); const w = Math.sin(t * 1.1) * 12
      c.fillStyle = '#fffaf2'; c.beginPath(); c.moveTo(-W, -130); for (let i = 0; i <= 26; i++) c.lineTo(-W + i * 100, -92 + w + Math.sin(i * 1.7 + t * .5) * 11); c.lineTo(W, -130); c.fill(); c.fillStyle = '#a9dcd6'; c.beginPath(); c.moveTo(-W, -150); for (let i = 0; i <= 26; i++) c.lineTo(-W + i * 100, -112 + w + Math.sin(i * 1.7 + t * .5) * 11); c.lineTo(W, -150); c.fill()
      c.fillStyle = '#ecd2a3'; for (let i = 0; i < 40; i++) { c.beginPath(); c.ellipse((i * 263) % 2100 - 1050, 40 + (i * 131) % 760, 9, 4, 0, 0, TAU); c.fill() }
      c.fillStyle = '#e8c48c'; for (const [x, y, a, b] of [[-560, 30, 130, 80], [-560, -50, 60, 60]]) { c.beginPath(); c.roundRect(x - a / 2, y - b, a, b, 8); c.fill() } c.strokeStyle = '#b77d62'; c.lineWidth = 5; c.beginPath(); c.moveTo(-560, -110); c.lineTo(-560, -160); c.stroke(); heart(c, -540, -148, 12, '#f08a80', 0)
      O(c, 470, 330, 34, 26, '#ffb9a0', 0); O(c, -330, 420, 24, 18, '#c9a7e8', 0)
    },
  },
  rooftop: {
    tint: 'rgba(60,40,120,.16)', live: true, night: true,
    bg(c, t) {
      c.fillStyle = grad(c, -1700, -200, '#2b2b66', '#d67f9a'); c.fillRect(-W, -2000, 2 * W, 2000); c.fillStyle = '#fff'; for (let i = 0; i < 90; i++) { c.globalAlpha = .35 + .45 * Math.abs(Math.sin(t * 1.4 + i)); c.beginPath(); c.arc((i * 233) % 2200 - 1100, -1700 + (i * 89) % 900, 2.5 + i % 3, 0, TAU); c.fill() } c.globalAlpha = 1
      O(c, 300, -1230, 96, 96, '#fff3c4', 0); c.globalAlpha = .16; O(c, 300, -1230, 170, 170, '#fff3c4', 0); c.globalAlpha = 1; skyline(c, true); R(c, -W, -330, 2 * W, 60, 0, '#b77d77', 8); for (let i = -9; i <= 9; i++) R(c, i * 130 - 24, -272, 48, 210, 8, '#cf9189', 7)
      c.fillStyle = grad(c, -60, 900, '#a9706f', '#7d4f5d'); c.fillRect(-W, -66, 2 * W, 1200); c.strokeStyle = 'rgba(75,46,57,.25)'; c.lineWidth = 6; for (let i = -9; i <= 9; i++) { c.beginPath(); c.moveTo(i * 150, -66); c.lineTo(i * 340, 1100); c.stroke() } plant(c, -560, 0, 1.1); plant(c, 570, 10, .9); bulbs(c, t, -960)
    },
  },
}
function tableItems(c, t, items = [], y) { items.forEach((it, i) => { const o = typeof it === 'string' ? { p: it } : it, x = o.x ?? (i - (items.length - 1) / 2) * 170; c.save(); c.translate(x, y - 40 * 1.35); c.scale(1.35, 1.35); drawProp(c, o.p, t, o.n ?? 1); c.restore() }) }
