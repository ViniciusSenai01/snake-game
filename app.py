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
        background: #1e293b;
        border-radius: 12px 12px 0 0;
        border: 2px solid #334155;
        border-bottom: none;
        font-size: 1.15rem;
        font-weight: 700;
    }
    .badge {
        background: #0f172a;
        padding: 6px 14px;
        border-radius: 8px;
        border: 1px solid #334155;
        color: #38bdf8;
    }
    #game-container {
        position: relative;
        width: 100%;
        max-width: 600px;
        aspect-ratio: 1 / 1;
        background: #0f172a;
        border: 2px solid #334155;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
        touch-action: none; /* Evita rolagem da tela no mobile */
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
    }
    #game-over-overlay {
        position: absolute;
        inset: 0;
        background: rgba(15, 23, 42, 0.88);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 20px;
        backdrop-filter: blur(4px);
    }
    #game-over-overlay h1 {
        color: #f87171;
        font-size: 2.4rem;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    #game-over-overlay p {
        font-size: 1.4rem;
        margin-bottom: 24px;
        color: #e2e8f0;
    }
    #final-score {
        color: #4ade80;
        font-weight: 800;
        font-size: 1.8rem;
    }
    #restart-btn {
        background: linear-gradient(135deg, #22c55e, #16a34a);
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
    <canvas id="gameCanvas" width="600" height="600"></canvas>
    <div id="game-over-overlay">
        <h1>Fim de Jogo</h1>
        <p>Placar final: <span id="final-score">0</span></p>
        <button id="restart-btn">Reiniciar</button>
    </div>
</div>

<div class="hint">
    Mova o mouse (PC) ou deslize o dedo na tela (Mobile) para guiar a cobrinha.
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

    // Lista de frutas que alternam a cada ponto
    const FRUITS = ['🍎', '🍌', '🍇', '🍓', '🍊', '🍉', '🍒', '🍍', '🥝', '🍑'];

    let snake = [];
    let angle = 0;
    let targetAngle = 0;
    let speed = 2.0; // Velocidade inicial baixa
    let score = 0;
    let currentFruit = null;
    let fruitIndex = 0;
    let isGameOver = false;
    let animationId = null;

    const SEGMENT_SPACING = 6; // Distância entre pontos da cobra
    const HEAD_RADIUS = 11;
    const FRUIT_RADIUS = 14;
    const INITIAL_LENGTH = 28; // Tamanho inicial em segmentos
    const GROW_AMOUNT = 14;    // Quanto cresce ao comer cada fruta

    // Posição inicial do mouse/touch (centro-direita)
    let pointer = { x: canvas.width / 2 + 80, y: canvas.height / 2 };

    function initGame() {
        isGameOver = false;
        score = 0;
        speed = 2.0;
        fruitIndex = 0;
        angle = 0;
        targetAngle = 0;

        // Inicia a cobrinha no centro da tela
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

            // Evita nascer exatamente em cima do corpo da cobrinha
            for (let i = 0; i < snake.length; i += 4) {
                const dist = Math.hypot(fx - snake[i].x, fy - snake[i].y);
                if (dist < 35) {
                    valid = false;
                    break;
                }
            }
        }

        currentFruit = {
            x: fx,
            y: fy,
            emoji: FRUITS[fruitIndex % FRUITS.length]
        };
        fruitIconEl.textContent = currentFruit.emoji;
    }

    // Atualiza posição do ponteiro (Mouse e Touch) com escala correta do Canvas
    function updatePointer(clientX, clientY) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        pointer.x = (clientX - rect.left) * scaleX;
        pointer.y = (clientY - rect.top) * scaleY;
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
        e.preventDefault(); // Impede scroll da página no celular
        if (e.touches.length > 0) {
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    restartBtn.addEventListener('click', initGame);

    function update() {
        const head = snake[0];

        // Calcula o ângulo em direção ao mouse/touch
        const dx = pointer.x - head.x;
        const dy = pointer.y - head.y;
        const distToPointer = Math.hypot(dx, dy);

        // Evita rotação brusca quando o mouse fica exatamente em cima da cabeça
        if (distToPointer > 8) {
            targetAngle = Math.atan2(dy, dx);
            let diff = targetAngle - angle;
            while (diff < -Math.PI) diff += Math.PI * 2;
            while (diff > Math.PI) diff -= Math.PI * 2;
            angle += diff * 0.14; // Curva suave
        }

        // Move a cabeça
        let newX = head.x + Math.cos(angle) * speed;
        let newY = head.y + Math.sin(angle) * speed;

        // Tela sem obstáculos (atravessa as bordas e reaparece do outro lado)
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
            speed += 0.25; // Aumenta a velocidade a cada fruta

            scoreEl.textContent = score;
            speedEl.textContent = (speed / 2.0).toFixed(1) + "x";

            // Cresce a cobrinha duplicando a cauda
            const tail = snake[snake.length - 1];
            for (let i = 0; i < GROW_AMOUNT; i++) {
                snake.push({ x: tail.x, y: tail.y });
            }

            spawnFruit();
        } else {
            snake.pop();
        }

        // Checa colisão com o próprio corpo (ignora os primeiros segmentos do pescoço e saltos de borda)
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

    function draw() {
        // Fundo sutil com grade
        ctx.fillStyle = '#0f172a';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = 'rgba(51, 65, 85, 0.25)';
        ctx.lineWidth = 1;
        const gridSize = 40;
        for (let x = 0; x <= canvas.width; x += gridSize) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, canvas.height);
            ctx.stroke();
        }
        for (let y = 0; y <= canvas.height; y += gridSize) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(canvas.width, y);
            ctx.stroke();
        }

        // Desenha a fruta
        if (currentFruit) {
            ctx.save();
            ctx.font = '28px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.shadowColor = 'rgba(255, 255, 255, 0.3)';
            ctx.shadowBlur = 12;
            ctx.fillText(currentFruit.emoji, currentFruit.x, currentFruit.y);
            ctx.restore();
        }

        // Desenha o corpo da cobrinha (da cauda para a cabeça)
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const isHead = (i === 0);
            const ratio = 1 - i / snake.length;
            const radius = isHead ? HEAD_RADIUS : Math.max(5, HEAD_RADIUS * (0.45 + 0.55 * ratio));

            ctx.beginPath();
            ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
            if (isHead) {
                ctx.fillStyle = '#4ade80';
            } else {
                // Degradê verde ao longo do corpo
                const green = Math.floor(150 + 70 * ratio);
                ctx.fillStyle = `rgb(34, ${green}, 94)`;
            }
            ctx.fill();
        }

        // Olhos da cobrinha na cabeça
        const head = snake[0];
        const eyeOffset = 5;
        const eyeDist = 5;
        const leftEyeX = head.x + Math.cos(angle - 0.5) * eyeDist;
        const leftEyeY = head.y + Math.sin(angle - 0.5) * eyeDist;
        const rightEyeX = head.x + Math.cos(angle + 0.5) * eyeDist;
        const rightEyeY = head.y + Math.sin(angle + 0.5) * eyeDist;

        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(leftEyeX, leftEyeY, 3, 0, Math.PI * 2);
        ctx.arc(rightEyeX, rightEyeY, 3, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#0f172a';
        ctx.beginPath();
        ctx.arc(leftEyeX + Math.cos(angle) * 1.2, leftEyeY + Math.sin(angle) * 1.2, 1.4, 0, Math.PI * 2);
        ctx.arc(rightEyeX + Math.cos(angle) * 1.2, rightEyeY + Math.sin(angle) * 1.2, 1.4, 0, Math.PI * 2);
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

    // Inicia automaticamente ao abrir a tela
    initGame();
</script>
</body>
</html>
"""

components.html(game_html, height=700, scrolling=False)
