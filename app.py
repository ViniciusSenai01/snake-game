import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Corrida na Pista",
    page_icon="🏎️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
            max-width: 720px;
        }
    </style>
""", unsafe_allow_html=True)

game_html = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * {
        box-sizing: border-box;
        user-select: none;
        margin: 0;
        padding: 0;
    }
    body {
        background: transparent;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #f8fafc;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    #hud {
        width: 100%;
        max-width: 560px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 16px;
        background: #0f172a;
        border: 2px solid #334155;
        border-bottom: none;
        border-radius: 12px 12px 0 0;
        font-weight: 700;
    }
    .stat {
        background: #1e293b;
        padding: 5px 12px;
        border-radius: 8px;
        color: #38bdf8;
    }
    #wrap {
        position: relative;
        width: 100%;
        max-width: 560px;
        aspect-ratio: 4 / 5;
        background: #15803d;
        border: 2px solid #334155;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        outline: none;
    }
    #gameover {
        position: absolute;
        inset: 0;
        background: rgba(15, 23, 42, 0.88);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 14px;
        text-align: center;
    }
    #gameover h1 {
        color: #f87171;
        font-size: 2rem;
    }
    #gameover p {
        font-size: 1.15rem;
    }
    #restart {
        background: #22c55e;
        color: #052e16;
        border: none;
        padding: 12px 24px;
        font-size: 1rem;
        font-weight: 800;
        border-radius: 8px;
        cursor: pointer;
    }
    #restart:hover {
        background: #4ade80;
    }
    .hint {
        margin-top: 8px;
        font-size: 0.88rem;
        color: #94a3b8;
        text-align: center;
    }
</style>
</head>
<body>

<div id="hud">
    <div>Pontos: <span id="score" class="stat">0</span></div>
    <div>Vel.: <span id="speed" class="stat">1.0x</span></div>
</div>

<div id="wrap">
    <canvas id="c" width="480" height="600" tabindex="0"></canvas>
    <div id="gameover">
        <h1>Fim de Jogo</h1>
        <p>Placar final: <strong id="final-score">0</strong></p>
        <button id="restart">Reiniciar</button>
    </div>
</div>

<div class="hint">
    Use as <b>setas do teclado</b> (<b>← / →</b> para mudar de faixa, <b>↑ / ↓</b> para acelerar ou frear).
</div>

<script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const scoreEl = document.getElementById('score');
    const speedEl = document.getElementById('speed');
    const gameoverEl = document.getElementById('gameover');
    const finalScoreEl = document.getElementById('final-score');
    const restartBtn = document.getElementById('restart');

    const ROAD_X = 70;
    const ROAD_W = 340;
    const LANE_W = ROAD_W / 3;
    const LANES = [
        ROAD_X + LANE_W * 0.5,
        ROAD_X + LANE_W * 1.5,
        ROAD_X + LANE_W * 2.5
    ];

    const PLAYER_W = 44;
    const PLAYER_H = 78;
    const ENEMY_W = 44;
    const ENEMY_H = 78;

    const keys = {};
    window.addEventListener('keydown', (e) => {
        if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
            e.preventDefault();
        }
        keys[e.key] = true;
        if ((e.key === 'r' || e.key === 'R') && isOver) {
            reset();
        }
    });
    window.addEventListener('keyup', (e) => {
        keys[e.key] = false;
    });

    let playerX = LANES[1];
    let playerY = canvas.height - 115;
    let speed = 5.0;
    let score = 0;
    let stripeOffset = 0;
    let enemies = [];
    let isOver = false;
    let animId = null;

    const enemyColors = ['#ef4444', '#3b82f6', '#a855f7', '#f97316', '#ec4899'];

    function spawnEnemy() {
        const lane = LANES[Math.floor(Math.random() * LANES.length)];
        const color = enemyColors[Math.floor(Math.random() * enemyColors.length)];
        enemies.push({
            x: lane,
            y: -90,
            color,
            extraSpeed: 1.5 + Math.random() * 2.5,
            scored: false
        });
    }

    function reset() {
        isOver = false;
        gameoverEl.style.display = 'none';
        playerX = LANES[1];
        playerY = canvas.height - 115;
        speed = 5.0;
        score = 0;
        stripeOffset = 0;
        enemies = [];
        scoreEl.textContent = '0';
        speedEl.textContent = '1.0x';

        spawnEnemy();
        enemies[0].y = -180;

        if (animId) cancelAnimationFrame(animId);
        loop();
    }

    restartBtn.addEventListener('click', reset);

    function drawCar(x, y, w, h, bodyColor, isPlayer) {
        ctx.save();
        ctx.translate(x, y);

        // Rodas
        ctx.fillStyle = '#090d16';
        ctx.fillRect(-w / 2 - 4, -h / 2 + 10, 5, 16);
        ctx.fillRect(w / 2 - 1, -h / 2 + 10, 5, 16);
        ctx.fillRect(-w / 2 - 4, h / 2 - 26, 5, 16);
        ctx.fillRect(w / 2 - 1, h / 2 - 26, 5, 16);

        // Lataria
        ctx.fillStyle = bodyColor;
        ctx.beginPath();
        ctx.roundRect(-w / 2, -h / 2, w, h, 9);
        ctx.fill();

        // Vidro / cabine
        ctx.fillStyle = '#e2e8f0';
        ctx.beginPath();
        ctx.roundRect(-w / 2 + 6, -h / 2 + 18, w - 12, h - 38, 5);
        ctx.fill();

        // Faróis
        ctx.fillStyle = isPlayer ? '#fef08a' : '#fde047';
        ctx.fillRect(-w / 2 + 5, -h / 2 + 2, 8, 5);
        ctx.fillRect(w / 2 - 13, -h / 2 + 2, 8, 5);

        ctx.restore();
    }

    function update() {
        if (keys['ArrowUp']) {
            speed = Math.min(13, speed + 0.12);
        } else if (keys['ArrowDown']) {
            speed = Math.max(3, speed - 0.15);
        } else {
            speed += (5.0 - speed) * 0.02;
        }

        const moveX = (keys['ArrowRight'] ? 1 : 0) - (keys['ArrowLeft'] ? 1 : 0);
        playerX += moveX * 5.2;

        const minX = ROAD_X + PLAYER_W / 2 + 6;
        const maxX = ROAD_X + ROAD_W - PLAYER_W / 2 - 6;
        playerX = Math.max(minX, Math.min(maxX, playerX));

        stripeOffset = (stripeOffset + speed) % 60;

        if (enemies.length === 0 || enemies[enemies.length - 1].y > 140) {
            if (Math.random() < 0.045) {
                spawnEnemy();
            }
        }

        for (let i = enemies.length - 1; i >= 0; i--) {
            const en = enemies[i];
            en.y += speed + en.extraSpeed;

            if (!en.scored && en.y > playerY) {
                en.scored = true;
                score += 1;
                scoreEl.textContent = String(score);
            }

            const hitX = Math.abs(playerX - en.x) < (PLAYER_W + ENEMY_W) * 0.42;
            const hitY = Math.abs(playerY - en.y) < (PLAYER_H + ENEMY_H) * 0.44;
            if (hitX && hitY) {
                isOver = true;
                finalScoreEl.textContent = String(score);
                gameoverEl.style.display = 'flex';
                return;
            }

            if (en.y > canvas.height + 90) {
                enemies.splice(i, 1);
            }
        }

        speedEl.textContent = (speed / 5.0).toFixed(1) + 'x';
    }

    function draw() {
        // Gramado nas laterais
        ctx.fillStyle = '#15803d';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Asfalto
        ctx.fillStyle = '#1e293b';
        ctx.fillRect(ROAD_X, 0, ROAD_W, canvas.height);

        // Bordas da pista
        ctx.fillStyle = '#ef4444';
        ctx.fillRect(ROAD_X - 8, 0, 8, canvas.height);
        ctx.fillRect(ROAD_X + ROAD_W, 0, 8, canvas.height);

        // Faixas tracejadas
        ctx.fillStyle = '#f8fafc';
        for (let laneIdx = 1; laneIdx < 3; laneIdx++) {
            const x = ROAD_X + LANE_W * laneIdx - 2;
            for (let y = -60 + stripeOffset; y < canvas.height; y += 60) {
                ctx.fillRect(x, y, 4, 30);
            }
        }

        // Rivais e jogador
        for (const en of enemies) {
            drawCar(en.x, en.y, ENEMY_W, ENEMY_H, en.color, false);
        }
        drawCar(playerX, playerY, PLAYER_W, PLAYER_H, '#facc15', true);
    }

    function loop() {
        if (isOver) return;
        update();
        draw();
        animId = requestAnimationFrame(loop);
    }

    reset();
</script>
</body>
</html>"""

components.html(game_html, height=660, scrolling=False)
