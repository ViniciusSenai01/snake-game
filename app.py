"""
🐍 Jogo da Cobrinha — Streamlit

Como rodar:
    pip install streamlit
    streamlit run app.py

Controles:
    - Computador: mova o ponteiro do mouse; a cobrinha vira em direção a ele.
    - Celular/tablet: toque ou deslize o dedo sobre o campo.

Regras:
    - Campo aberto, sem obstáculos (as bordas se conectam).
    - Cada fruta = +1 ponto, a cobrinha cresce, acelera e a fruta muda.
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
# ao mouse/toque. O Streamlit apenas hospeda e serve a página.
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
    --snake: #3a3fb8;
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
  #score.pop { animation: pop .25s ease-out; }
  @keyframes pop { 0% { transform: scale(1); } 40% { transform: scale(1.35); } 100% { transform: scale(1); } }

  .field { position: relative; width: 100%; aspect-ratio: 1 / 1; border-radius: 16px; overflow: hidden;
           border: 3px solid var(--line); background: #9fd183; }
  canvas { display: block; width: 100%; height: 100%; touch-action: none; cursor: crosshair; }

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

  .hint { margin-top: 8px; text-align: center; color: var(--muted); font-size: 15px; }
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
    <canvas id="game" width="600" height="600" aria-label="Campo do jogo da cobrinha"></canvas>
    <div class="overlay" id="overlay" role="dialog" aria-live="assertive">
      <h2>Fim de jogo</h2>
      <div class="final">Placar final<b id="finalScore">0</b></div>
      <div class="record" id="recordMsg"></div>
      <button id="restart" type="button">Reiniciar</button>
    </div>
  </div>

  <p class="hint">Mova o mouse ou deslize o dedo: a cobrinha vai em direção ao ponteiro.</p>
</div>

<script>
(() => {
  const N = 20;                 // células por lado
  const CELL = 30;              // px por célula (canvas 600x600)
  const SIZE = N * CELL;
  const FRUITS = ["🍎", "🍌", "🍇", "🍊", "🍓", "🍉", "🍒", "🥝", "🍍", "🍑"];
  const START_DELAY = 240;      // ms por passo no início (devagar)
  const MIN_DELAY = 70;         // limite de velocidade
  const SPEEDUP = 9;            // ms a menos por fruta

  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const $score = document.getElementById("score");
  const $best = document.getElementById("best");
  const $level = document.getElementById("level");
  const $fruitNow = document.getElementById("fruitNow");
  const $overlay = document.getElementById("overlay");
  const $final = document.getElementById("finalScore");
  const $recordMsg = document.getElementById("recordMsg");

  let snake, dir, fruit, fruitEmoji, score, best = 0, over, pointer = null, timer;

  try { best = parseInt(localStorage.getItem("cobrinha_recorde") || "0", 10) || 0; } catch (e) {}
  $best.textContent = best;

  const delay = () => Math.max(MIN_DELAY, START_DELAY - SPEEDUP * score);

  function randomFruitEmoji(except) {
    let e;
    do { e = FRUITS[Math.floor(Math.random() * FRUITS.length)]; } while (e === except);
    return e;
  }

  function placeFruit() {
    const free = [];
    for (let x = 0; x < N; x++)
      for (let y = 0; y < N; y++)
        if (!snake.some(s => s.x === x && s.y === y)) free.push({ x, y });
    return free[Math.floor(Math.random() * free.length)];
  }

  function reset() {
    clearTimeout(timer);
    snake = [{ x: 6, y: 10 }, { x: 5, y: 10 }, { x: 4, y: 10 }];
    dir = { x: 1, y: 0 };
    score = 0;
    over = false;
    fruitEmoji = randomFruitEmoji(null);
    fruit = placeFruit();
    $score.textContent = 0;
    $level.textContent = 1;
    $fruitNow.textContent = fruitEmoji;
    $overlay.classList.remove("show");
    timer = setTimeout(step, 600);
  }

  // Direção desejada: em direção ao ponteiro, sem permitir marcha à ré
  function chooseDir() {
    if (!pointer) return dir;
    const hx = (snake[0].x + 0.5) * CELL, hy = (snake[0].y + 0.5) * CELL;
    const dx = pointer.x - hx, dy = pointer.y - hy;
    if (Math.hypot(dx, dy) < CELL * 0.6) return dir;
    const h = { x: Math.sign(dx), y: 0 };
    const v = { x: 0, y: Math.sign(dy) };
    const options = Math.abs(dx) >= Math.abs(dy) ? [h, v] : [v, h];
    for (const c of options) {
      if (c.x === 0 && c.y === 0) continue;
      if (c.x === -dir.x && c.y === -dir.y) continue;
      return c;
    }
    return dir;
  }

  function step() {
    if (over) return;
    dir = chooseDir();
    const head = {
      x: (snake[0].x + dir.x + N) % N,   // sem paredes: as bordas se conectam
      y: (snake[0].y + dir.y + N) % N,
    };
    const eating = head.x === fruit.x && head.y === fruit.y;
    const body = eating ? snake : snake.slice(0, -1);   // a ponta da cauda libera o lugar

    if (body.some(s => s.x === head.x && s.y === head.y)) { return gameOver(); }

    snake.unshift(head);
    if (eating) {
      score++;
      fruitEmoji = randomFruitEmoji(fruitEmoji);
      fruit = placeFruit();
      $score.textContent = score;
      $level.textContent = score + 1;
      $fruitNow.textContent = fruitEmoji;
      $score.classList.remove("pop"); void $score.offsetWidth; $score.classList.add("pop");
    } else {
      snake.pop();
    }
    timer = setTimeout(step, delay());
  }

  function gameOver() {
    over = true;
    $final.textContent = score;
    let msg = "";
    if (score > best) {
      best = score;
      $best.textContent = best;
      msg = score > 0 ? "Novo recorde!" : "";
      try { localStorage.setItem("cobrinha_recorde", String(best)); } catch (e) {}
    }
    $recordMsg.textContent = msg;
    $overlay.classList.add("show");
    document.getElementById("restart").focus({ preventScroll: true });
  }

  // ---------- Entrada: mouse e toque (Pointer Events) ----------
  function updatePointer(ev) {
    const r = canvas.getBoundingClientRect();
    pointer = {
      x: (ev.clientX - r.left) * (SIZE / r.width),
      y: (ev.clientY - r.top) * (SIZE / r.height),
    };
  }
  canvas.addEventListener("pointermove", updatePointer);
  canvas.addEventListener("pointerdown", updatePointer);
  canvas.addEventListener("touchmove", e => e.preventDefault(), { passive: false });
  document.getElementById("restart").addEventListener("click", reset);
  window.addEventListener("keydown", e => {
    if (over && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); reset(); }
  });

  // ---------- Desenho ----------
  function drawField() {
    for (let x = 0; x < N; x++)
      for (let y = 0; y < N; y++) {
        ctx.fillStyle = (x + y) % 2 ? "#a3d687" : "#97cc7b";
        ctx.fillRect(x * CELL, y * CELL, CELL, CELL);
      }
  }

  function drawSnake() {
    const len = snake.length;
    for (let i = len - 1; i >= 0; i--) {
      const s = snake[i];
      const t = len > 1 ? i / (len - 1) : 0;           // 0 = cabeça, 1 = cauda
      const light = 38 + t * 18;
      ctx.fillStyle = i === 0 ? "#2a2f9a" : `hsl(236, 55%, ${light}%)`;
      const pad = i === 0 ? 1 : 3 + t * 2;
      const x = s.x * CELL + pad, y = s.y * CELL + pad, w = CELL - pad * 2;
      ctx.beginPath();
      ctx.roundRect(x, y, w, w, 9);
      ctx.fill();
    }
    // olhos
    const h = snake[0];
    const cx = (h.x + 0.5) * CELL, cy = (h.y + 0.5) * CELL;
    const px = -dir.y, py = dir.x;                      // perpendicular
    for (const side of [-1, 1]) {
      const ex = cx + dir.x * 6 + px * side * 6;
      const ey = cy + dir.y * 6 + py * side * 6;
      ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(ex, ey, 4.2, 0, 7); ctx.fill();
      ctx.fillStyle = "#101a15"; ctx.beginPath(); ctx.arc(ex + dir.x * 1.5, ey + dir.y * 1.5, 2, 0, 7); ctx.fill();
    }
  }

  function drawFruit(time) {
    const bob = Math.sin(time / 220) * 2;
    ctx.font = (CELL * 0.88) + "px 'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#000";
    ctx.fillText(fruitEmoji, (fruit.x + 0.5) * CELL, (fruit.y + 0.55) * CELL + bob);
  }

  function frame(time) {
    drawField();
    drawFruit(time);
    drawSnake();
    requestAnimationFrame(frame);
  }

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
  requestAnimationFrame(frame);
  fitFrame();
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=760, scrolling=False)
