import streamlit as st
import streamlit.components.v1 as components

# Configuração da página
st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilo CSS para limpar a interface padrão do Streamlit e focar no jogo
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

# Código HTML5 + CSS + JS embutido no Streamlit
game_html = """
<!DOCTYPE html>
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
    #game-container {
        position: relative;
        width: 100%;
        max-width: 600px;
        aspect-ratio: 1 / 1;
        background: #15803d;
        border: 2px solid #166534;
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
    <div>Fruta: <span id="fruit-icon">🍎</span></div>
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
    Use o <b>mouse</b>, as <b>setas do teclado</b> (PC) ou o <b>toque na tela</b> (Mobile) para guiar a cobrinha.
</div>

<script>
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreEl = document.getElementById('score');
    const speedEl = document.getElementById('speed');
    const fruitIconEl = document.getElementById('fruit-icon');
    const overlay = document.getElementById('game-over-overlay');
    const finalScoreEl = document.getElementById('final-score');
    const restartBtn = document.getElementById('restart-btn');

    // Lista de frutas com paleta de cores (base, clara para brilho, escura para escamas)
    const FRUITS = [
        { emoji: '🍎', base: '#ef4444', light: '#fca5a5', dark: '#991b1b' }, // Maçã (vermelho)
        { emoji: '🍌', base: '#eab308', light: '#fef08a', dark: '#854d0e' }, // Banana (amarelo)
        { emoji: '🍇', base: '#a855f7', light: '#d8b4fe', dark: '#581c87' }, // Uva (roxo)
        { emoji: '🍓', base: '#f43f5e', light: '#fda4af', dark: '#9f1239' }, // Morango (rosa/vermelho)
        { emoji: '🍊', base: '#f97316', light: '#fdba74', dark: '#9a3412' }, // Laranja
        { emoji: '🍉', base: '#ec4899', light: '#f9a8d4', dark: '#831843' }, // Melancia (rosa vibrante)
        { emoji: '🍒', base: '#dc2626', light: '#f87171', dark: '#7f1d1d' }, // Cereja (vermelho escuro)
        { emoji: '🍍', base: '#f59e0b', light: '#fde68a', dark: '#92400e' }, // Abacaxi (dourado)
        { emoji: '🥝', base: '#84cc16', light: '#bef264', dark: '#3f6212' }, // Kiwi (verde limão)
        { emoji: '🍑', base: '#fb923c', light: '#fed7aa', dark: '#9a3412' }  // Pêssego
    ];

    // Cor inicial da cobrinha antes de pegar a primeira fruta
    const DEFAULT_SNAKE_COLOR = { base: '#22c55e', light: '#86efac', dark: '#14532d' };

    let snake = [];
    let currentColor = DEFAULT_SNAKE_COLOR;
    let angle = 0;
    let targetAngle = 0;
    let speed = 2.0; // Velocidade inicial baixa
    let score = 0;
    let currentFruit = null;
    let fruitIndex = 0;
    let isGameOver = false;
    let animationId = null;

    // Modo de controle: 'pointer' (mouse/touch) ou 'keyboard' (setas)
    let controlMode = 'pointer';
    let keysPressed = {};

    const HEAD_RADIUS = 11;
    const FRUIT_RADIUS = 14;
    const INITIAL_LENGTH = 28;
    const GROW_AMOUNT = 14;

    let pointer = { x: canvas.width / 2 + 80, y: canvas.height / 2 };

    // Pré-renderiza o fundo de gramado em um canvas auxiliar para alta performance
    const grassCanvas = document.createElement('canvas');
    grassCanvas.width = canvas.width;
    grassCanvas.height = canvas.height;
    const gCtx = grassCanvas.getContext('2d');

    function buildGrassTexture() {
        const tileSize = 50;
        // Padrão xadrez suave de campo gramado
        for (let x = 0; x < grassCanvas.width; x += tileSize) {
            for (let y = 0; y < grassCanvas.height; y += tileSize) {
                const isEven = ((x / tileSize) + (y / tileSize)) % 2 === 0;
                gCtx.fillStyle = isEven ? '#2e7d32' : '#358839';
                gCtx.fillRect(x, y, tileSize, tileSize);
            }
        }

        // Ruído fino de textura de grama (folhinhas e sombras)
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

    function initGame() {
        isGameOver = false;
        score = 0;
        speed = 2.0;
        fruitIndex = 0;
        angle = 0;
        targetAngle = 0;
        currentColor = DEFAULT_SNAKE_COLOR;
        controlMode = 'pointer';
        keysPressed = {};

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
                if (dist < 35) {
                    valid = false;
                    break;
                }
            }
        }

        const fruitData = FRUITS[fruitIndex % FRUITS.length];
        currentFruit = {
            x: fx,
            y: fy,
            emoji: fruitData.emoji,
            color: { base: fruitData.base, light: fruitData.light, dark: fruitData.dark }
        };
        fruitIconEl.textContent = currentFruit.emoji;
    }

    // Atualiza posição do ponteiro (Mouse e Touch)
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

    // Controle pelas setas do teclado
    window.addEventListener('keydown', (e) => {
        const arrowKeys = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
        if (arrowKeys.includes(e.key)) {
            e.preventDefault(); // Evita rolar a página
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

    function update() {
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

        // Suaviza a curva em direção ao ângulo alvo
        let diff = targetAngle - angle;
        while (diff < -Math.PI) diff += Math.PI * 2;
        while (diff > Math.PI) diff -= Math.PI * 2;
        angle += diff * (controlMode === 'keyboard' ? 0.22 : 0.14);

        let newX = head.x + Math.cos(angle) * speed;
        let newY = head.y + Math.sin(angle) * speed;

        // Tela sem obstáculos (atravessa as bordas)
        if (newX < 0) newX = canvas.width;
        if (newX > canvas.width) newX = 0;
        if (newY < 0) newY = canvas.height;
        if (newY > canvas.height) newY = 0;

        snake.unshift({ x: newX, y: newY });

        // Checa colisão com a fruta
        const distToFruit = Math.hypot(newX - currentFruit.x, newY - currentFruit.y);
        if (distToFruit < HEAD_RADIUS + FRUIT_RADIUS) {
            score += 1;
            fruitIndex += 1;
            speed += 0.25;

            // A cobrinha assume a cor da fruta coletada
            currentColor = currentFruit.color;

            scoreEl.textContent = score;
            speedEl.textContent = (speed / 2.0).toFixed(1) + "x";

            const tail = snake[snake.length - 1];
            for (let i = 0; i < GROW_AMOUNT; i++) {
                snake.push({ x: tail.x, y: tail.y });
            }

            spawnFruit();
        } else {
            snake.pop();
        }

        // Checa colisão com o próprio corpo
        const minSafeIndex = 24;
        for (let i = minSafeIndex; i < snake.length; i++) {
            const seg = snake[i];
            const dist = Math.hypot(newX - seg.x, newY - seg.y);
            if (dist < HEAD_RADIUS * 1.1) {
                endGame();
                return;
            }
        }
    }

    function drawSnakeScales(seg, prevSeg, radius, index) {
        // Calcula direção do segmento para orientar as escamas
        const segAngle = prevSeg
            ? Math.atan2(prevSeg.y - seg.y, prevSeg.x - seg.x)
            : angle;

        ctx.save();
        ctx.translate(seg.x, seg.y);
        ctx.rotate(segAngle);

        // Corpo base com sombra suave para volume 3D
        const grad = ctx.createRadialGradient(-radius * 0.25, -radius * 0.25, radius * 0.1, 0, 0, radius);
        grad.addColorStop(0, currentColor.light);
        grad.addColorStop(0.55, currentColor.base);
        grad.addColorStop(1, currentColor.dark);

        ctx.beginPath();
        ctx.arc(0, 0, radius, 0, Math.PI * 2);
        ctx.fillStyle = grad;
        ctx.fill();

        // Desenha textura de escamas em intervalos regulares ao longo do corpo
        if (index % 2 === 0 && radius > 5) {
            ctx.strokeStyle = currentColor.dark;
            ctx.lineWidth = 1.2;
            ctx.globalAlpha = 0.55;

            // Escama central em formato de arco
            ctx.beginPath();
            ctx.arc(-radius * 0.15, 0, radius * 0.68, -Math.PI * 0.45, Math.PI * 0.45);
            ctx.stroke();

            // Brilho sutil acompanhando a escama
            ctx.strokeStyle = currentColor.light;
            ctx.lineWidth = 0.9;
            ctx.globalAlpha = 0.45;
            ctx.beginPath();
            ctx.arc(-radius * 0.28, 0, radius * 0.55, -Math.PI * 0.35, Math.PI * 0.35);
            ctx.stroke();
        }

        ctx.restore();
    }

    function draw() {
        // Desenha o gramado pré-renderizado
        ctx.drawImage(grassCanvas, 0, 0);

        // Desenha a fruta com leve sombra no gramado
        if (currentFruit) {
            ctx.save();
            ctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
            ctx.beginPath();
            ctx.ellipse(currentFruit.x, currentFruit.y + 12, 12, 6, 0, 0, Math.PI * 2);
            ctx.fill();

            ctx.font = '28px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(currentFruit.emoji, currentFruit.x, currentFruit.y);
            ctx.restore();
        }

        // Desenha o corpo da cobrinha da cauda para a cabeça com escamas
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const prevSeg = i > 0 ? snake[i - 1] : null;
            const ratio = 1 - i / snake.length;
            const radius = (i === 0) ? HEAD_RADIUS : Math.max(4.5, HEAD_RADIUS * (0.42 + 0.58 * ratio));

            drawSnakeScales(seg, prevSeg, radius, i);
        }

        // Olhos da cobrinha na cabeça
        const head = snake[0];
        const eyeDist = 5;
        const leftEyeX = head.x + Math.cos(angle - 0.55) * eyeDist;
        const leftEyeY = head.y + Math.sin(angle - 0.55) * eyeDist;
        const rightEyeX = head.x + Math.cos(angle + 0.55) * eyeDist;
        const rightEyeY = head.y + Math.sin(angle + 0.55) * eyeDist;

        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(leftEyeX, leftEyeY, 3.2, 0, Math.PI * 2);
        ctx.arc(rightEyeX, rightEyeY, 3.2, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#0f172a';
        ctx.beginPath();
        ctx.arc(leftEyeX + Math.cos(angle) * 1.2, leftEyeY + Math.sin(angle) * 1.2, 1.5, 0, Math.PI * 2);
        ctx.arc(rightEyeX + Math.cos(angle) * 1.2, rightEyeY + Math.sin(angle) * 1.2, 1.5, 0, Math.PI * 2);
        ctx.fill();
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
</html>
"""

components.html(game_html, height=700, scrolling=False)
