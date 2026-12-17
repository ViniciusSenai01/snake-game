"""
🐍 Jogo da Cobrinha — Streamlit

Como rodar:
    pip install streamlit
    streamlit run app.py

Controles:
    - Mouse: a cobrinha segue o ponteiro, virando suavemente.
    - Celular/tablet: toque ou deslize o dedo sobre o campo.
    - Teclado: setas (ou W A S D). Duas setas juntas fazem diagonal.

Regras:
    - Campo de gramado aberto, sem obstáculos (as bordas se conectam).
    - Cada fruta = +1 ponto: a cobrinha cresce, acelera, muda para a cor
      da fruta (com textura de escamas) e a próxima fruta é diferente.
    - O jogo termina quando a cobrinha encosta nela mesma.
"""

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Esconde elementos padrão do Streamlit e ajusta o fundo da página
st.markdown(
    """
    <style>
        #MainMenu, header, footer {visibility: hidden;}
        .stApp {background: #101a15;}
        .block-container {padding: 0.5rem 0.5rem 0 0.5rem; max-width: 640px;}
        iframe {border: 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

# O jogo roda no navegador (canvas + JavaScript) para ter resposta imediata
# ao mouse, ao toque e ao teclado. O Streamlit apenas hospeda a página.
GAME_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;700;800&display=swap" rel="stylesheet">
<style>
  :root {
    --ink: #101a15;
    --panel: #1b2b22;
    --line: #2f4638;
    --text: #eaf5e4;
    --muted: #9db8a6;
    --accent: #ffd23f;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    background: var(--ink);
    color: var(--text);
    font-family: "Baloo 2", system-ui, -apple-system, "Segoe UI", sans-serif;
    -webkit-user-select: none; user-select: none;
    -webkit-tap-highlight-color: transparent;
  }
  .wrap { width: 100%; max-width: 580px; margin: 0 auto; padding: 6px 8px 12px; }

  .hud { display: flex; gap: 8px; margin-bottom: 8px; }
  .stat {
    flex: 1; background: var(--panel); border: 1px solid var(--line);
    border-radius: 12px; padding: 4px 12px; line-height: 1.1;
  }
  .stat small { display: block; color: var(--muted); font-size: 13px; font-weight: 500; }
  .stat b { font-size: 28px; font-weight: 800; font-variant-numeric: tabular-nums; }
  .stat.score b { color: var(--accent); }
  #fruitNow { font-size: 28px; }
  #score.pop { animation: pop .25s ease-out; display: inline-block; }
  @keyframes pop { 0% { transform: scale(1); } 40% { transform: scale(1.35); } 100% { transform: scale(1); } }

  .field { position: relative; width: 100%; aspect-ratio: 1 / 1; border-radius: 16px; overflow: hidden;
           border: 3px solid var(--line); background: #3d8f3a; }
  canvas { display: block; width: 100%; height: 100%; touch-action: none; cursor: crosshair; outline: none; }

  .overlay {
    position: absolute; inset: 0; display: none; flex-direction: column;
    align-items: center; justify-content: center; gap: 6px; text-align: center;
    background: rgba(16, 26, 21, .78); backdrop-filter: blur(2px); padding: 16px;
  }
  .overlay.show { display: flex; }
  .overlay h2 { font-size: clamp(34px, 9vw, 52px); font-weight: 800; line-height: 1; }
  .overlay .final { font-size: 22px; color: var(--muted); }
  .overlay .final b { color: var(--accent); font-size: 40px; display: block; line-height: 1.1; }
  .overlay .record { color: var(--accent); font-weight: 700; min-height: 24px; }
  button#restart {
    margin-top: 8px; font: inherit; font-size: 22px; font-weight: 700;
    background: var(--accent); color: #2a2200; border: 0; border-radius: 999px;
    padding: 8px 30px; cursor: pointer; box-shadow: 0 4px 0 #b8940f;
    transition: transform .08s, box-shadow .08s;
  }
  button#restart:active { transform: translateY(3px); box-shadow: 0 1px 0 #b8940f; }
  button#restart:focus-visible { outline: 3px solid #fff; outline-offset: 3px; }

  .hint { margin-top: 8px; text-align: center; color: var(--muted); font-size: 15px; line-height: 1.25; }
  @media (prefers-reduced-motion: reduce) { #score.pop { animation: none; } }
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div class="stat score"><small>Placar</small><b id="score">0</b></div>
    <div class="stat"><small>Recorde</small><b id="best">0</b></div>
    <div class="stat"><small>Velocidade</small><b id="level">1</b></div>
    <div class="stat"><small>Fruta</small><span id="fruitNow">🍎</span></div>
  </div>

  <div class="field">
    <canvas id="game" tabindex="0" aria-label="Campo do jogo da cobrinha"></canvas>
    <div class="overlay" id="overlay" role="dialog" aria-live="assertive">
      <h2>Fim de jogo</h2>
      <div class="final">Placar final<b id="finalScore">0</b></div>
      <div class="record" id="recordMsg"></div>
      <button id="restart" type="button">Reiniciar</button>
    </div>
  </div>

  <p class="hint">Mova o mouse, deslize o dedo ou use as setas do teclado.<br>
  Para usar o teclado, clique uma vez no campo.</p>
</div>

<script>
(() => {
  // ------------------------------------------------------------------
  // Configuração
  // ------------------------------------------------------------------
  const S = 600;                    // tamanho lógico do campo (px)
  const DPR = Math.min(2, window.devicePixelRatio || 1);
  const TAU = Math.PI * 2;

  const SP = 8;                     // distância entre segmentos do corpo
  const R = 13;                     // raio do corpo
  const HR = 15;                    // raio da cabeça
  const START_SPEED = 100;          // px/s no início (devagar)
  const SPEED_INC = 9;              // px/s a mais por fruta
  const MAX_SPEED = 250;
  const TURN = 4.2;                 // velocidade máxima de curva (rad/s)
  const GROW = 4;                   // segmentos novos por fruta
  const BODY_SKIP = 8;              // segmentos próximos à cabeça não colidem

  // Cada fruta tem uma cor própria; a cobrinha assume essa cor.
  const FRUITS = [
    { e: "🍎", c: "#e53935" },    // maçã: vermelho
    { e: "🍌", c: "#fdd835" },    // banana: amarelo
    { e: "🍇", c: "#8e44ad" },    // uva: roxo
    { e: "🍊", c: "#fb8c00" },    // laranja: laranja
    { e: "🍓", c: "#ff4081" },    // morango: rosa
    { e: "🍉", c: "#0b5d3b" },    // melancia: verde-escuro
    { e: "🍒", c: "#8b1538" },    // cereja: vinho
    { e: "🥝", c: "#aed53a" },    // kiwi: verde-limão
    { e: "🍍", c: "#b8860b" },    // abacaxi: dourado
    { e: "🍑", c: "#ffab91" },    // pêssego: salmão
  ];
  const START_COLOR = "#3f51b5";

  const canvas = document.getElementById("game");
  canvas.width = canvas.height = S * DPR;
  const ctx = canvas.getContext("2d");
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);

  const $score = document.getElementById("score");
  const $best = document.getElementById("best");
  const $level = document.getElementById("level");
  const $fruitNow = document.getElementById("fruitNow");
  const $overlay = document.getElementById("overlay");
  const $final = document.getElementById("finalScore");
  const $recordMsg = document.getElementById("recordMsg");
  const $restart = document.getElementById("restart");

  // ------------------------------------------------------------------
  // Utilidades
  // ------------------------------------------------------------------
  const mod = v => ((v % S) + S) % S;
  const wd = (a, b) => { let d = b - a; if (d > S / 2) d -= S; else if (d < -S / 2) d += S; return d; };
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  const shade = (c, f) => c.map(v => Math.max(0, Math.min(255, v * f)));
  const lighten = (c, t) => c.map(v => v + (255 - v) * t);

  // Desenha uma forma e, se estiver perto da borda, também o "reflexo" do outro lado
  function wraps(x, y, r, fn) {
    const xs = [0], ys = [0];
    if (x < r) xs.push(S); else if (x > S - r) xs.push(-S);
    if (y < r) ys.push(S); else if (y > S - r) ys.push(-S);
    for (const ox of xs) for (const oy of ys) fn(x + ox, y + oy);
  }

  // ------------------------------------------------------------------
  // Fundo: gramado desenhado uma única vez em um canvas separado
  // ------------------------------------------------------------------
  function makeGrass() {
    let seed = 20240607;
    const rand = () => {                // gerador pseudo-aleatório (sempre o mesmo gramado)
      seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const g = document.createElement("canvas");
    g.width = g.height = S * DPR;
    const c = g.getContext("2d");
    c.scale(DPR, DPR);

    const base = c.createRadialGradient(S / 2, S / 2, S * 0.1, S / 2, S / 2, S * 0.78);
    base.addColorStop(0, "#5cb54d");
    base.addColorStop(1, "#3d8f3a");
    c.fillStyle = base;
    c.fillRect(0, 0, S, S);

    // faixas de corte do cortador de grama
    for (let i = 0; i < 10; i += 2) {
      c.fillStyle = "rgba(255,255,255,0.05)";
      c.fillRect(i * 60, 0, 60, S);
    }
    // manchas suaves claras e escuras
    for (let i = 0; i < 70; i++) {
      c.fillStyle = rand() > 0.5 ? "rgba(20,70,20,0.07)" : "rgba(170,230,120,0.07)";
      c.beginPath();
      c.arc(rand() * S, rand() * S, 18 + rand() * 40, 0, TAU);
      c.fill();
    }
    // milhares de folhinhas de grama
    const palette = ["#2f7d32", "#3c9a3f", "#4caf50", "#66bb6a", "#2e6f30", "#7ccf6a", "#8bd070"];
    c.lineCap = "round";
    for (let i = 0; i < 9000; i++) {
      const x = rand() * S, y = rand() * S;
      const len = 5 + rand() * 9;
      const a = -Math.PI / 2 + (rand() - 0.5) * 1.0;
      c.strokeStyle = palette[(rand() * palette.length) | 0];
      c.lineWidth = 0.8 + rand() * 1.1;
      c.globalAlpha = 0.5 + rand() * 0.45;
      c.beginPath();
      c.moveTo(x, y);
      c.quadraticCurveTo(x + Math.cos(a) * len * 0.5 + (rand() - 0.5) * 3, y + Math.sin(a) * len * 0.5,
                         x + Math.cos(a) * len, y + Math.sin(a) * len);
      c.stroke();
    }
    c.globalAlpha = 1;
    // algumas florzinhas
    for (let i = 0; i < 22; i++) {
      const x = 20 + rand() * (S - 40), y = 20 + rand() * (S - 40);
      c.fillStyle = "rgba(255,255,255,0.85)";
      for (let k = 0; k < 5; k++) {
        c.beginPath();
        c.arc(x + Math.cos(k * TAU / 5) * 2.6, y + Math.sin(k * TAU / 5) * 2.6, 1.7, 0, TAU);
        c.fill();
      }
      c.fillStyle = "#ffd23f";
      c.beginPath(); c.arc(x, y, 1.6, 0, TAU); c.fill();
    }
    // vinheta nas bordas
    const vg = c.createRadialGradient(S / 2, S / 2, S * 0.45, S / 2, S / 2, S * 0.78);
    vg.addColorStop(0, "rgba(0,30,0,0)");
    vg.addColorStop(1, "rgba(0,30,0,0.28)");
    c.fillStyle = vg;
    c.fillRect(0, 0, S, S);
    return g;
  }
  const grass = makeGrass();

  // ------------------------------------------------------------------
  // Estado do jogo
  // ------------------------------------------------------------------
  let segs, angle, targetAngle, score, best = 0, over, overlayShown;
  let fruit, fruitIdx, pending, growTimer, waveIdx, waveColor, particles;
  let mode = "pointer", pointer = null, lastKeyTime = 0;
  const down = new Set();

  try { best = parseInt(localStorage.getItem("cobrinha_recorde") || "0", 10) || 0; } catch (e) {}
  $best.textContent = best;

  const currentSpeed = () => Math.min(MAX_SPEED, START_SPEED + SPEED_INC * score);

  function nextFruitIdx(except) {
    let i;
    do { i = Math.floor(Math.random() * FRUITS.length); } while (i === except);
    return i;
  }

  function placeFruit() {
    for (let t = 0; t < 300; t++) {
      const x = 40 + Math.random() * (S - 80), y = 40 + Math.random() * (S - 80);
      if (segs.every(s => Math.hypot(wd(s.x, x), wd(s.y, y)) > 60)) return { x, y };
    }
    return { x: S / 2, y: S / 2 };
  }

  function reset() {
    const base = hex(START_COLOR);
    segs = [];
    for (let i = 0; i < 14; i++) {
      segs.push({ x: 160 - i * SP, y: S / 2, a: 0, col: base.slice(), tgt: base.slice() });
    }
    angle = targetAngle = 0;
    score = 0;
    over = false;
    overlayShown = false;
    pending = 0; growTimer = 0;
    waveIdx = Infinity; waveColor = base;
    particles = [];
    fruitIdx = nextFruitIdx(-1);
    fruit = placeFruit();
    $score.textContent = 0;
    $level.textContent = 1;
    $fruitNow.textContent = FRUITS[fruitIdx].e;
    $overlay.classList.remove("show");
    canvas.focus({ preventScroll: true });
  }

  // ------------------------------------------------------------------
  // Atualização (a cada quadro, com tempo real => movimento fluido)
  // ------------------------------------------------------------------
  function update(dt) {
    if (over) return;
    const head = segs[0];

    // direção desejada: ponteiro/toque ou teclado
    if (mode === "pointer" && pointer) {
      const dx = pointer.x - head.x, dy = pointer.y - head.y;
      if (Math.hypot(dx, dy) > 16) targetAngle = Math.atan2(dy, dx);
    }
    let diff = targetAngle - angle;
    diff = Math.atan2(Math.sin(diff), Math.cos(diff));
    const maxTurn = TURN * dt;
    angle += Math.max(-maxTurn, Math.min(maxTurn, diff));

    // cabeça avança; as bordas se conectam
    const sp = currentSpeed();
    head.x = mod(head.x + Math.cos(angle) * sp * dt);
    head.y = mod(head.y + Math.sin(angle) * sp * dt);
    head.a = angle;

    // cada segmento segue o anterior mantendo a distância fixa
    const n = segs.length;
    for (let i = 1; i < n; i++) {
      const p = segs[i - 1], s = segs[i];
      const dx = wd(s.x, p.x), dy = wd(s.y, p.y);
      const d = Math.hypot(dx, dy);
      if (d > SP) {
        const m = (d - SP) / d;
        s.x = mod(s.x + dx * m);
        s.y = mod(s.y + dy * m);
        s.a = Math.atan2(dy, dx);
      }
    }

    // crescimento gradual da cauda
    if (pending > 0) {
      growTimer += dt;
      if (growTimer > 0.05) {
        growTimer = 0; pending--;
        const t = segs[segs.length - 1];
        segs.push({ x: t.x, y: t.y, a: t.a, col: t.col.slice(), tgt: t.tgt.slice() });
      }
    }

    // onda de cor: a nova cor desce da cabeça até a cauda
    if (waveIdx < segs.length) {
      waveIdx += 150 * dt;
      const lim = Math.min(segs.length, Math.floor(waveIdx) + 1);
      for (let i = 0; i < lim; i++) segs[i].tgt = waveColor;
    }
    const k = 1 - Math.exp(-dt * 9);
    for (const s of segs) {
      for (let j = 0; j < 3; j++) s.col[j] += (s.tgt[j] - s.col[j]) * k;
    }

    // comeu a fruta?
    if (Math.hypot(wd(head.x, fruit.x), wd(head.y, fruit.y)) < 27) eat();

    // bateu no próprio corpo?
    for (let i = BODY_SKIP; i < segs.length; i++) {
      const s = segs[i];
      if (Math.hypot(wd(head.x, s.x), wd(head.y, s.y)) < 18) { gameOver(); break; }
    }

    // partículas
    for (const p of particles) { p.x += p.vx * dt; p.y += p.vy * dt; p.life -= dt; p.vx *= 0.96; p.vy *= 0.96; }
    particles = particles.filter(p => p.life > 0);
  }

  function eat() {
    const f = FRUITS[fruitIdx];
    for (let i = 0; i < 16; i++) {
      const a = Math.random() * TAU, v = 60 + Math.random() * 140;
      particles.push({ x: fruit.x, y: fruit.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v,
                       life: 0.45 + Math.random() * 0.3, color: hex(f.c) });
    }
    score++;
    pending += GROW;
    waveColor = hex(f.c);          // a cobrinha assume a cor da fruta
    waveIdx = 0;
    fruitIdx = nextFruitIdx(fruitIdx);
    fruit = placeFruit();
    $score.textContent = score;
    $level.textContent = score + 1;
    $fruitNow.textContent = FRUITS[fruitIdx].e;
    $score.classList.remove("pop"); void $score.offsetWidth; $score.classList.add("pop");
  }

  function gameOver() {
    over = true;
    $final.textContent = score;
    let msg = "";
    if (score > best) {
      best = score;
      $best.textContent = best;
      msg = "Novo recorde!";
      try { localStorage.setItem("cobrinha_recorde", String(best)); } catch (e) {}
    }
    $recordMsg.textContent = msg;
    setTimeout(() => {                 // pequena pausa para ver a batida
      overlayShown = true;
      $overlay.classList.add("show");
      $restart.focus({ preventScroll: true });
    }, 450);
  }

  // ------------------------------------------------------------------
  // Desenho
  // ------------------------------------------------------------------
  const bodyRadius = (i, n) => R * Math.min(1, 0.4 + ((n - 1 - i) / 16) * 0.6);

  function drawFruit(time) {
    const f = FRUITS[fruitIdx], c = hex(f.c);
    const bob = Math.sin(time / 230) * 2.5;
    // brilho suave na cor da fruta
    const halo = ctx.createRadialGradient(fruit.x, fruit.y, 2, fruit.x, fruit.y, 30);
    halo.addColorStop(0, rgb(c, 0.45));
    halo.addColorStop(1, rgb(c, 0));
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(fruit.x, fruit.y, 30, 0, TAU); ctx.fill();
    // sombra
    ctx.fillStyle = "rgba(0,0,0,0.22)";
    ctx.beginPath(); ctx.ellipse(fruit.x + 2, fruit.y + 15, 11, 4, 0, 0, TAU); ctx.fill();
    // fruta
    ctx.font = "32px 'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#000";
    ctx.fillText(f.e, fruit.x, fruit.y + bob);
  }

  function drawSnake(time) {
    const n = segs.length;

    // sombra do corpo (um único caminho, sem acúmulo de transparência)
    ctx.fillStyle = "rgba(0,0,0,0.24)";
    ctx.beginPath();
    for (let i = n - 1; i >= 0; i--) {
      const s = segs[i], r = i === 0 ? HR : bodyRadius(i, n);
      wraps(s.x + 3, s.y + 5, r, (x, y) => { ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, TAU); });
    }
    ctx.fill();

    // corpo com escamas: da cauda para a cabeça, cada anel cobre o anterior
    for (let i = n - 1; i >= 1; i--) {
      const s = segs[i], r = bodyRadius(i, n), c = s.col;
      const fill = shade(c, i % 2 ? 1.0 : 0.9);          // alterna o tom: padrão de escamas
      const edge = rgb(shade(c, 0.5), 0.9);
      const shine = rgb(lighten(c, 0.5), 0.6);
      wraps(s.x, s.y, r, (x, y) => {
        ctx.beginPath(); ctx.arc(x, y, r, 0, TAU);
        ctx.fillStyle = rgb(fill); ctx.fill();
        ctx.lineWidth = 1.6; ctx.strokeStyle = edge; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, r * 0.6, s.a - 1.15, s.a + 1.15);
        ctx.lineWidth = 1.7; ctx.strokeStyle = shine; ctx.stroke();
      });
    }

    // cabeça
    const h = segs[0], a = angle, hc = h.col;
    // língua que entra e sai
    const tl = Math.max(0, Math.sin(time / 260)) * 11;
    if (tl > 1) {
      const tx = h.x + Math.cos(a) * (HR + tl), ty = h.y + Math.sin(a) * (HR + tl);
      ctx.strokeStyle = "#e5253d"; ctx.lineWidth = 2; ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(h.x + Math.cos(a) * HR, h.y + Math.sin(a) * HR); ctx.lineTo(tx, ty);
      ctx.moveTo(tx, ty); ctx.lineTo(tx + Math.cos(a + 0.5) * 4, ty + Math.sin(a + 0.5) * 4);
      ctx.moveTo(tx, ty); ctx.lineTo(tx + Math.cos(a - 0.5) * 4, ty + Math.sin(a - 0.5) * 4);
      ctx.stroke();
    }
    wraps(h.x, h.y, HR, (x, y) => {
      const g = ctx.createRadialGradient(x - 4, y - 4, 2, x, y, HR);
      g.addColorStop(0, rgb(lighten(hc, 0.25)));
      g.addColorStop(1, rgb(shade(hc, 0.85)));
      ctx.beginPath(); ctx.arc(x, y, HR, 0, TAU);
      ctx.fillStyle = g; ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = rgb(shade(hc, 0.45), 0.95); ctx.stroke();
      // olhos
      for (const side of [-1, 1]) {
        const ex = x + Math.cos(a) * 6 + Math.cos(a + Math.PI / 2) * side * 7;
        const ey = y + Math.sin(a) * 6 + Math.sin(a + Math.PI / 2) * side * 7;
        ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(ex, ey, 4.6, 0, TAU); ctx.fill();
        ctx.fillStyle = "#101a15"; ctx.beginPath();
        ctx.arc(ex + Math.cos(a) * 1.6, ey + Math.sin(a) * 1.6, 2.4, 0, TAU); ctx.fill();
      }
    });
  }

  function drawParticles() {
    for (const p of particles) {
      ctx.fillStyle = rgb(p.color, Math.min(1, p.life * 2.5));
      ctx.beginPath(); ctx.arc(p.x, p.y, 3.2, 0, TAU); ctx.fill();
    }
  }

  // ------------------------------------------------------------------
  // Laço principal (requestAnimationFrame, passo variável => fluido)
  // ------------------------------------------------------------------
  let last = performance.now();
  function frame(time) {
    const dt = Math.min(0.05, (time - last) / 1000);
    last = time;
    update(dt);
    ctx.drawImage(grass, 0, 0, S, S);
    drawFruit(time);
    drawSnake(time);
    drawParticles();
    requestAnimationFrame(frame);
  }

  // ------------------------------------------------------------------
  // Entrada: mouse, toque e teclado
  // ------------------------------------------------------------------
  function updatePointer(ev) {
    const r = canvas.getBoundingClientRect();
    pointer = { x: (ev.clientX - r.left) * (S / r.width), y: (ev.clientY - r.top) * (S / r.height) };
    // se o teclado foi usado agora há pouco, um tremor do mouse não retoma o controle
    if (ev.pointerType === "mouse" && performance.now() - lastKeyTime < 1500) return;
    mode = "pointer";
  }
  canvas.addEventListener("pointermove", updatePointer);
  canvas.addEventListener("pointerdown", ev => { canvas.focus({ preventScroll: true }); updatePointer(ev); });
  canvas.addEventListener("touchmove", e => e.preventDefault(), { passive: false });
  $restart.addEventListener("click", reset);

  const KEYMAP = {
    arrowleft: "l", arrowright: "r", arrowup: "u", arrowdown: "d",
    a: "l", d: "r", w: "u", s: "d",
  };
  function applyKeys() {
    const dx = (down.has("r") ? 1 : 0) - (down.has("l") ? 1 : 0);
    const dy = (down.has("d") ? 1 : 0) - (down.has("u") ? 1 : 0);
    if (dx || dy) targetAngle = Math.atan2(dy, dx);   // soltou tudo: segue reto
  }
  function onKeyDown(e) {
    const k = KEYMAP[e.key.toLowerCase()];
    if (k) {
      e.preventDefault();
      down.add(k);
      mode = "keys";
      lastKeyTime = performance.now();
      applyKeys();
    } else if (overlayShown && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      reset();
    }
  }
  function onKeyUp(e) {
    const k = KEYMAP[e.key.toLowerCase()];
    if (k) { down.delete(k); applyKeys(); }
  }
  window.addEventListener("keydown", onKeyDown);
  window.addEventListener("keyup", onKeyUp);
  window.addEventListener("blur", () => down.clear());

  // O Streamlit coloca o jogo dentro de um iframe: também escutamos o teclado da
  // página principal, para as setas funcionarem sem precisar clicar antes.
  try {
    const pd = window.parent.document;
    pd.addEventListener("keydown", onKeyDown);
    pd.addEventListener("keyup", onKeyUp);
    window.addEventListener("pagehide", () => {
      pd.removeEventListener("keydown", onKeyDown);
      pd.removeEventListener("keyup", onKeyUp);
    });
  } catch (e) { /* sem acesso à página principal: vale o clique no campo */ }

  // Ajusta a altura do iframe do Streamlit ao conteúdo (quando suportado)
  function fitFrame() {
    try {
      window.parent.postMessage({
        isStreamlitMessage: true, type: "streamlit:setFrameHeight",
        height: document.documentElement.scrollHeight + 4
      }, "*");
    } catch (e) {}
  }
  window.addEventListener("resize", fitFrame);

  reset();
  try { window.focus(); } catch (e) {}
  requestAnimationFrame(t => { last = t; frame(t); });
  fitFrame();
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=770, scrolling=False)
