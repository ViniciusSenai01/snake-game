import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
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
            max-width: 700px;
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
        -webkit-user-select: none;
        margin: 0;
        padding: 0;
    }
    body {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        background-color: transparent;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #f8fafc;
        overflow: hidden;
    }
    #hud {
        width: 100%;
        max-width: 600px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 20px;
        background: #14532d;
        border-radius: 12px 12px 0 0;
        border: 2px solid #166534;
        border-bottom: none;
        font-size: 1.15rem;
        font-weight: 700;
        color: #f0fdf4;
    }
    .badge {
        background: #052e16;
        padding: 6px 14px;
        border-radius: 8px;
        border: 1px solid #166534;
        color: #86efac;
    }
    #fruit-swatch {
        display: inline-block;
        width: 18px;
        height: 18px;
        border-radius: 50%;
        vertical-align: middle;
        border: 2px solid #ffffff;
        margin-left: 4px;
    }
    #game-container {
        position: relative;
        width: 100%;
        max-width: 600px;
        aspect-ratio: 1 / 1;
        background: #15803d;
        border: 3px solid #7f1d1d;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
        touch-action: none;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.45);
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
        outline: none;
    }
    #game-over-overlay {
        position: absolute;
        inset: 0;
        background: rgba(5, 46, 22, 0.88);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 20px;
        backdrop-filter: blur(4px);
    }
    #game-over-overlay h1 {
        color: #fca5a5;
        font-size: 2.4rem;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    #game-over-overlay p {
        font-size: 1.4rem;
        margin-bottom: 24px;
        color: #f0fdf4;
    }
    #final-score {
        color: #86efac;
        font-weight: 800;
        font-size: 1.8rem;
    }
    #restart-btn {
        background: linear-gradient(135deg, #22c55e, #15803d);
        color: #ffffff;
        border: none;
        padding: 14px 32px;
        font-size: 1.15rem;
        font-weight: 700;
        border-radius: 10px;
        cursor: pointer;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        box-shadow: 0 4px 14px rgba(34, 197, 94, 0.4);
    }
    #restart-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(34, 197, 94, 0.6);
    }
    #restart-btn:active {
        transform: scale(0.96);
    }
    .hint {
        margin-top: 10px;
        font-size: 0.9rem;
        color: #94a3b8;
        text-align: center;
    }
</style>
</head>
<body>

<div id="hud">
    <div>Placar: <span id="score" class="badge">0</span></div>
    <div>Fruta: <span id="fruit-name" class="badge">Maçã <span id="fruit-swatch"></span></span></div>
    <div>Velocidade: <span id="speed" class="badge">1.0x</span></div>
</div>

<div id="game-container">
    <canvas id="gameCanvas" width="600" height="600" tabindex="0"></canvas>
    <div id="game-over-overlay">
        <h1>Fim de Jogo</h1>
        <p>Placar final: <span id="final-score">0</span></p>
        <button id="restart-btn">Reiniciar</button>
    </div>
</div>

<div class="hint">
    Use o <b>mouse</b>, as <b>setas do teclado</b> (PC) ou o <b>toque na tela</b> (Mobile). Encostar na parede encerra o jogo!
</div>

<script>
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreEl = document.getElementById('score');
    const speedEl = document.getElementById('speed');
    const fruitNameEl = document.getElementById('fruit-name');
    const overlay = document.getElementById('game-over-overlay');
    const finalScoreEl = document.getElementById('final-score');
    const restartBtn = document.getElementById('restart-btn');

    const FRUITS = [
        { name: 'Maçã', shape: 'round', base: '#ef4444', light: '#fca5a5', dark: '#991b1b' },
        { name: 'Banana', shape: 'banana', base: '#eab308', light: '#fef08a', dark: '#854d0e' },
        { name: 'Uva', shape: 'berry', base: '#a855f7', light: '#e9d5ff', dark: '#581c87' },
        { name: 'Morango', shape: 'strawberry', base: '#f43f5e', light: '#fda4af', dark: '#9f1239' },
        { name: 'Laranja', shape: 'round', base: '#f97316', light: '#fed7aa', dark: '#9a3412' },
        { name: 'Melancia', shape: 'melon', base: '#ec4899', light: '#fbcfe8', dark: '#831843' },
        { name: 'Cereja', shape: 'cherry', base: '#dc2626', light: '#fca5a5', dark: '#7f1d1d' },
        { name: 'Abacaxi', shape: 'pineapple', base: '#f59e0b', light: '#fde68a', dark: '#92400e' },
        { name: 'Kiwi', shape: 'round', base: '#84cc16', light: '#ecfccb', dark: '#3f6212' },
        { name: 'Pêssego', shape: 'peach', base: '#fb923c', light: '#ffedd5', dark: '#9a3412' }
    ];

    const DEFAULT_SNAKE_COLOR = { base: '#22c55e', light: '#86efac', dark: '#14532d' };

    let snake = [];
    let currentColor = DEFAULT_SNAKE_COLOR;
    let angle = 0;
    let targetAngle = 0;
    let speed = 2.0;
    let score = 0;
    let currentFruit = null;
    let fruitIndex = 0;
    let isGameOver = false;
    let animationId = null;
    let tick = 0;

    let particles = [];
    let bursts = [];
    let floatingTexts = [];

    let controlMode = 'pointer';
    let keysPressed = {};

    const HEAD_RADIUS = 12;
    const FRUIT_RADIUS = 13;
    const INITIAL_LENGTH = 28;
    const GROW_AMOUNT = 14;

    let pointer = { x: canvas.width / 2 + 80, y: canvas.height / 2 };

    const grassCanvas = document.createElement('canvas');
    grassCanvas.width = canvas.width;
    grassCanvas.height = canvas.height;
    const gCtx = grassCanvas.getContext('2d');

    function buildGrassTexture() {
        const tileSize = 50;
        for (let x = 0; x < grassCanvas.width; x += tileSize) {
            for (let y = 0; y < grassCanvas.height; y += tileSize) {
                const isEven = ((x / tileSize) + (y / tileSize)) % 2 === 0;
                gCtx.fillStyle = isEven ? '#2e7d32' : '#358839';
                gCtx.fillRect(x, y, tileSize, tileSize);
            }
        }
        for (let i = 0; i < 1600; i++) {
            const x = Math.random() * grassCanvas.width;
            const y = Math.random() * grassCanvas.height;
            const h = 3 + Math.random() * 6;
            const lean = (Math.random() - 0.5) * 4;
            gCtx.strokeStyle = Math.random() > 0.45
                ? 'rgba(134, 239, 172, 0.18)'
                : 'rgba(20, 83, 45, 0.28)';
            gCtx.lineWidth = 1.2;
            gCtx.beginPath();
            gCtx.moveTo(x, y);
            gCtx.lineTo(x + lean, y - h);
            gCtx.stroke();
        }
    }
    buildGrassTexture();

    function updateFruitHud(fruit) {
        fruitNameEl.innerHTML = `${fruit.name} <span id="fruit-swatch" style="background:${fruit.base};"></span>`;
    }

    function initGame() {
        isGameOver = false;
        score = 0;
        speed = 2.0;
        fruitIndex = 0;
        angle = 0;
        targetAngle = 0;
        tick = 0;
        currentColor = DEFAULT_SNAKE_COLOR;
        controlMode = 'pointer';
        keysPressed = {};
        particles = [];
        bursts = [];
        floatingTexts = [];

        snake = [];
        const startX = canvas.width / 2;
        const startY = canvas.height / 2;
        for (let i = 0; i < INITIAL_LENGTH; i++) {
            snake.push({ x: startX - i * 2.5, y: startY });
        }

        pointer = { x: startX + 100, y: startY };

        scoreEl.textContent = score;
        speedEl.textContent = "1.0x";
        overlay.style.display = 'none';

        spawnFruit();

        if (animationId) cancelAnimationFrame(animationId);
        gameLoop();
    }

    function spawnFruit() {
        const margin = 45;
        let valid = false;
        let fx, fy;

        while (!valid) {
            fx = margin + Math.random() * (canvas.width - margin * 2);
            fy = margin + Math.random() * (canvas.height - margin * 2);
            valid = true;

            for (let i = 0; i < snake.length; i += 4) {
                const dist = Math.hypot(fx - snake[i].x, fy - snake[i].y);
                if (dist < 38) {
                    valid = false;
                    break;
                }
            }
        }

        const f = FRUITS[fruitIndex % FRUITS.length];
        currentFruit = {
            x: fx,
            y: fy,
            name: f.name,
            shape: f.shape,
            color: { base: f.base, light: f.light, dark: f.dark }
        };
        updateFruitHud(currentFruit);
    }

    function triggerEatAnimation(x, y, color) {
        bursts.push({
            x, y,
            radius: 8,
            maxRadius: 42,
            alpha: 1,
            color: color.light
        });

        for (let i = 0; i < 16; i++) {
            const pAngle = (Math.PI * 2 * i) / 16 + (Math.random() - 0.5) * 0.3;
            const pSpeed = 1.8 + Math.random() * 3.2;
            particles.push({
                x, y,
                vx: Math.cos(pAngle) * pSpeed,
                vy: Math.sin(pAngle) * pSpeed,
                radius: 3.5 + Math.random() * 3,
                alpha: 1,
                color: i % 2 === 0 ? color.base : color.light
            });
        }

        floatingTexts.push({
            x, y: y - 8,
            vy: -1.4,
            alpha: 1,
            text: '+1'
        });
    }

    function updatePointer(clientX, clientY) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        pointer.x = (clientX - rect.left) * scaleX;
        pointer.y = (clientY - rect.top) * scaleY;
        controlMode = 'pointer';
    }

    canvas.addEventListener('mousemove', (e) => {
        updatePointer(e.clientX, e.clientY);
    });

    canvas.addEventListener('touchstart', (e) => {
        if (e.touches.length > 0) {
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    canvas.addEventListener('touchmove', (e) => {
        e.preventDefault();
        if (e.touches.length > 0) {
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    window.addEventListener('keydown', (e) => {
        const arrowKeys = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
        if (arrowKeys.includes(e.key)) {
            e.preventDefault();
            keysPressed[e.key] = true;
            controlMode = 'keyboard';
            updateKeyboardAngle();
        }
    });

    window.addEventListener('keyup', (e) => {
        if (keysPressed[e.key]) {
            delete keysPressed[e.key];
        }
    });

    function updateKeyboardAngle() {
        let dx = 0;
        let dy = 0;
        if (keysPressed['ArrowLeft']) dx -= 1;
        if (keysPressed['ArrowRight']) dx += 1;
        if (keysPressed['ArrowUp']) dy -= 1;
        if (keysPressed['ArrowDown']) dy += 1;

        if (dx !== 0 || dy !== 0) {
            targetAngle = Math.atan2(dy, dx);
        }
    }

    restartBtn.addEventListener('click', initGame);

    function updateEffects() {
        for (let i = bursts.length - 1; i >= 0; i--) {
            const b = bursts[i];
            b.radius += 2.2;
            b.alpha -= 0.055;
            if (b.alpha <= 0) bursts.splice(i, 1);
        }

        for (let i = particles.length - 1; i >= 0; i--) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.vx *= 0.94;
            p.vy *= 0.94;
            p.alpha -= 0.035;
            if (p.alpha <= 0) particles.splice(i, 1);
        }

        for (let i = floatingTexts.length - 1; i >= 0; i--) {
            const ft = floatingTexts[i];
            ft.y += ft.vy;
            ft.alpha -= 0.025;
            if (ft.alpha <= 0) floatingTexts.splice(i, 1);
        }
    }

    function update() {
        tick++;
        updateEffects();

        const head = snake[0];

        if (controlMode === 'pointer') {
            const dx = pointer.x - head.x;
            const dy = pointer.y - head.y;
            const distToPointer = Math.hypot(dx, dy);
            if (distToPointer > 8) {
                targetAngle = Math.atan2(dy, dx);
            }
        } else if (controlMode === 'keyboard') {
            updateKeyboardAngle();
        }

        let diff = targetAngle - angle;
        while (diff < -Math.PI) diff += Math.PI * 2;
        while (diff > Math.PI) diff -= Math.PI * 2;
        angle += diff * (controlMode === 'keyboard' ? 0.22 : 0.14);

        const newX = head.x + Math.cos(angle) * speed;
        const newY = head.y + Math.sin(angle) * speed;

        if (
            newX - HEAD_RADIUS < 0 ||
            newX + HEAD_RADIUS > canvas.width ||
            newY - HEAD_RADIUS < 0 ||
            newY + HEAD_RADIUS > canvas.height
        ) {
            endGame();
            return;
        }

        snake.unshift({ x: newX, y: newY });

        const distToFruit = Math.hypot(newX - currentFruit.x, newY - currentFruit.y);
        if (distToFruit < HEAD_RADIUS + FRUIT_RADIUS) {
            const eatenFruit = currentFruit;
            score += 1;
            fruitIndex += 1;
            speed += 0.25;
            currentColor = eatenFruit.color;

            scoreEl.textContent = score;
            speedEl.textContent = (speed / 2.0).toFixed(1) + "x";

            triggerEatAnimation(eatenFruit.x, eatenFruit.y, eatenFruit.color);

            const tail = snake[snake.length - 1];
            for (let i = 0; i < GROW_AMOUNT; i++) {
                snake.push({ x: tail.x, y: tail.y });
            }

            spawnFruit();
        } else {
            snake.pop();
        }

        const minSafeIndex = 24;
        for (let i = minSafeIndex; i < snake.length; i++) {
            const seg = snake[i];
            const dist = Math.hypot(newX - seg.x, newY - seg.y);
            if (dist < HEAD_RADIUS * 1.05) {
                endGame();
                return;
            }
        }
    }

    function drawSolidFruit(fruit) {
        const pulse = 1 + Math.sin(tick * 0.08) * 0.07;
        const r = FRUIT_RADIUS * pulse;

        ctx.save();
        ctx.translate(fruit.x, fruit.y);

        ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
        ctx.beginPath();
        ctx.ellipse(0, r * 0.9, r * 0.85, r * 0.38, 0, 0, Math.PI * 2);
        ctx.fill();

        const grad = ctx.createRadialGradient(-r * 0.3, -r * 0.3, r * 0.1, 0, 0, r * 1.1);
        grad.addColorStop(0, fruit.color.light);
        grad.addColorStop(0.55, fruit.color.base);
        grad.addColorStop(1, fruit.color.dark);

        ctx.fillStyle = grad;
        ctx.strokeStyle = fruit.color.dark;
        ctx.lineWidth = 2;

        if (fruit.shape === 'banana') {
            ctx.rotate(-0.4);
            ctx.beginPath();
            ctx.arc(0, 4, r * 1.15, Math.PI * 1.15, Math.PI * 1.85);
            ctx.arc(0, -1, r * 0.82, Math.PI * 1.82, Math.PI * 1.18, true);
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
        } else if (fruit.shape === 'strawberry') {
            ctx.beginPath();
            ctx.moveTo(0, r * 1.15);
            ctx.bezierCurveTo(r * 1.25, r * 0.3, r * 1.05, -r * 0.95, 0, -r * 0.8);
            ctx.bezierCurveTo(-r * 1.05, -r * 0.95, -r * 1.25, r * 0.3, 0, r * 1.15);
            ctx.fill();
            ctx.stroke();

            ctx.fillStyle = '#16a34a';
            ctx.beginPath();
            ctx.ellipse(0, -r * 0.85, r * 0.55, r * 0.22, 0, 0, Math.PI * 2);
            ctx.fill();
        } else {
            ctx.beginPath();
            ctx.arc(0, 0, r, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();

            ctx.fillStyle = fruit.color.light;
            ctx.beginPath();
            ctx.arc(-r * 0.32, -r * 0.32, r * 0.22, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = '#5c2c0c';
            ctx.lineWidth = 2.5;
            ctx.beginPath();
            ctx.moveTo(0, -r * 0.85);
            ctx.lineTo(2, -r * 1.28);
            ctx.stroke();

            ctx.fillStyle = '#22c55e';
            ctx.beginPath();
            ctx.ellipse(r * 0.35, -r * 1.1, r * 0.35, r * 0.16, -0.4, 0, Math.PI * 2);
            ctx.fill();
        }

        ctx.restore();
    }

    function drawSnakeScales(seg, prevSeg, radius, index) {
        const segAngle = prevSeg
            ? Math.atan2(prevSeg.y - seg.y, prevSeg.x - seg.x)
            : angle;

        ctx.save();
        ctx.translate(seg.x, seg.y);
        ctx.rotate(segAngle);

        const grad = ctx.createRadialGradient(-radius * 0.25, -radius * 0.25, radius * 0.1, 0, 0, radius);
        grad.addColorStop(0, currentColor.light);
        grad.addColorStop(0.55, currentColor.base);
        grad.addColorStop(1, currentColor.dark);

        ctx.beginPath();
        ctx.arc(0, 0, radius, 0, Math.PI * 2);
        ctx.fillStyle = grad;
        ctx.fill();

        if (index % 2 === 0 && radius > 5) {
            ctx.strokeStyle = currentColor.dark;
            ctx.lineWidth = 1.3;
            ctx.globalAlpha = 0.65;

            ctx.beginPath();
            ctx.arc(-radius * 0.15, 0, radius * 0.68, -Math.PI * 0.45, Math.PI * 0.45);
            ctx.stroke();

            ctx.strokeStyle = currentColor.light;
            ctx.lineWidth = 0.9;
            ctx.globalAlpha = 0.5;
            ctx.beginPath();
            ctx.arc(-radius * 0.28, 0, radius * 0.55, -Math.PI * 0.35, Math.PI * 0.35);
            ctx.stroke();
        }

        ctx.restore();
    }

    function drawDetailedHead(head) {
        ctx.save();
        ctx.translate(head.x, head.y);
        ctx.rotate(angle);

        const tongueCycle = Math.sin(tick * 0.16);
        if (tongueCycle > 0.15) {
            const ext = (tongueCycle - 0.15) * 14;
            const fork = 3.5 + Math.sin(tick * 0.45) * 1.5;
            ctx.strokeStyle = '#ef4444';
            ctx.lineWidth = 2;
            ctx.lineCap = 'round';

            ctx.beginPath();
            ctx.moveTo(HEAD_RADIUS * 0.85, 0);
            ctx.lineTo(HEAD_RADIUS + ext, 0);
            ctx.lineTo(HEAD_RADIUS + ext + 4, -fork);
            ctx.moveTo(HEAD_RADIUS + ext, 0);
            ctx.lineTo(HEAD_RADIUS + ext + 4, fork);
            ctx.stroke();
        }

        const headGrad = ctx.createRadialGradient(-2, -3, 2, 0, 0, HEAD_RADIUS * 1.35);
        headGrad.addColorStop(0, currentColor.light);
        headGrad.addColorStop(0.55, currentColor.base);
        headGrad.addColorStop(1, currentColor.dark);

        ctx.fillStyle = headGrad;
        ctx.strokeStyle = currentColor.dark;
        ctx.lineWidth = 1.6;

        ctx.beginPath();
        ctx.moveTo(-HEAD_RADIUS * 0.85, -HEAD_RADIUS * 0.95);
        ctx.bezierCurveTo(
            HEAD_RADIUS * 0.35, -HEAD_RADIUS * 1.15,
            HEAD_RADIUS * 1.25, -HEAD_RADIUS * 0.65,
            HEAD_RADIUS * 1.35, 0
        );
        ctx.bezierCurveTo(
            HEAD_RADIUS * 1.25, HEAD_RADIUS * 0.65,
            HEAD_RADIUS * 0.35, HEAD_RADIUS * 1.15,
            -HEAD_RADIUS * 0.85, HEAD_RADIUS * 0.95
        );
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        ctx.strokeStyle = currentColor.dark;
        ctx.lineWidth = 1.1;
        ctx.globalAlpha = 0.6;
        ctx.beginPath();
        ctx.moveTo(-4, -5);
        ctx.lineTo(3, -3);
        ctx.lineTo(8, 0);
        ctx.lineTo(3, 3);
        ctx.lineTo(-4, 5);
        ctx.stroke();
        ctx.globalAlpha = 1;

        ctx.fillStyle = currentColor.dark;
        ctx.beginPath();
        ctx.arc(HEAD_RADIUS * 1.02, -3.2, 1.2, 0, Math.PI * 2);
        ctx.arc(HEAD_RADIUS * 1.02, 3.2, 1.2, 0, Math.PI * 2);
        ctx.fill();

        const eyeX = HEAD_RADIUS * 0.25;
        const eyeY = HEAD_RADIUS * 0.68;

        [-1, 1].forEach((side) => {
            const y = side * eyeY;
            ctx.fillStyle = '#fef08a';
            ctx.beginPath();
            ctx.ellipse(eyeX, y, 4.2, 3.2, side * 0.2, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = '#090d16';
            ctx.beginPath();
            ctx.ellipse(eyeX + 0.6, y, 1.3, 2.5, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            ctx.arc(eyeX + 1.3, y - 1, 0.9, 0, Math.PI * 2);
            ctx.fill();
        });

        ctx.restore();
    }

    function drawEffects() {
        for (const b of bursts) {
            ctx.save();
            ctx.strokeStyle = b.color;
            ctx.globalAlpha = Math.max(0, b.alpha);
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(b.x, b.y, b.radius, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
        }

        for (const p of particles) {
            ctx.save();
            ctx.fillStyle = p.color;
            ctx.globalAlpha = Math.max(0, p.alpha);
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }

        for (const ft of floatingTexts) {
            ctx.save();
            ctx.font = 'bold 18px Arial';
            ctx.textAlign = 'center';
            ctx.fillStyle = '#ffffff';
            ctx.strokeStyle = '#052e16';
            ctx.lineWidth = 3;
            ctx.globalAlpha = Math.max(0, ft.alpha);
            ctx.strokeText(ft.text, ft.x, ft.y);
            ctx.fillText(ft.text, ft.x, ft.y);
            ctx.restore();
        }
    }

    function draw() {
        ctx.drawImage(grassCanvas, 0, 0);

        ctx.strokeStyle = 'rgba(239, 68, 68, 0.45)';
        ctx.lineWidth = 4;
        ctx.strokeRect(2, 2, canvas.width - 4, canvas.height - 4);

        if (currentFruit) {
            drawSolidFruit(currentFruit);
        }

        for (let i = snake.length - 1; i >= 1; i--) {
            const seg = snake[i];
            const prevSeg = snake[i - 1];
            const ratio = 1 - i / snake.length;
            const radius = Math.max(4.5, HEAD_RADIUS * 0.92 * (0.42 + 0.58 * ratio));
            drawSnakeScales(seg, prevSeg, radius, i);
        }

        if (snake.length > 0) {
            drawDetailedHead(snake[0]);
        }

        drawEffects();
    }

    function endGame() {
        isGameOver = true;
        finalScoreEl.textContent = score;
        overlay.style.display = 'flex';
        cancelAnimationFrame(animationId);
    }

    function gameLoop() {
        if (isGameOver) return;
        update();
        draw();
        animationId = requestAnimationFrame(gameLoop);
    }

    initGame();
</script>
</body>
</html>"""

components.html(game_html, height=700, scrolling=False)
