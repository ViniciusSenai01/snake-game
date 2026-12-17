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

    // Efeitos visuais de coleta (partículas, anel e texto +1)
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

    // Gramado pré-renderizado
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
