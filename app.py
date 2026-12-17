import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Corrida - 2 Voltas",
    page_icon="🏁",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 1rem;
            max-width: 780px;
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
        max-width: 720px;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        gap: 8px;
        padding: 10px 16px;
        background: #0f172a;
        border: 2px solid #334155;
        border-bottom: none;
        border-radius: 12px 12px 0 0;
        font-weight: 700;
        font-size: 0.98rem;
    }
    .stat {
        background: #1e293b;
        padding: 5px 12px;
        border-radius: 8px;
        color: #38bdf8;
    }
    .stat-lap {
        color: #4ade80;
    }
    #wrap {
        position: relative;
        width: 100%;
        max-width: 720px;
        aspect-ratio: 16 / 10;
        background: #0284c7;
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
    #end-screen {
        position: absolute;
        inset: 0;
        background: rgba(2, 6, 23, 0.88);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 14px;
        text-align: center;
        padding: 20px;
    }
    #end-screen h1 {
        font-size: 2rem;
        color: #4ade80;
    }
    #end-screen p {
        font-size: 1.1rem;
        color: #e2e8f0;
    }
    #restart-btn {
        background: #22c55e;
        color: #052e16;
        border: none;
        padding: 12px 26px;
        font-size: 1rem;
        font-weight: 800;
        border-radius: 8px;
        cursor: pointer;
    }
    #restart-btn:hover {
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
    <div>Volta: <span id="lap-hud" class="stat stat-lap">1 / 2</span></div>
    <div>Posição: <span id="pos-hud" class="stat">1º / 4</span></div>
    <div>Pontos: <span id="score-hud" class="stat">0</span></div>
    <div>Vel.: <span id="speed-hud" class="stat">0 km/h</span></div>
</div>

<div id="wrap">
    <canvas id="c" width="720" height="450" tabindex="0"></canvas>
    <div id="end-screen">
        <h1 id="end-title">Corrida Encerrada!</h1>
        <p id="end-summary"></p>
        <button id="restart-btn">Correr Novamente</button>
    </div>
</div>

<div class="hint">
    Setas <b>← / →</b> para esterçar na pista e <b>↑ / ↓</b> para acelerar ou frear. Complete <b>2 voltas</b>!
</div>

<script>
    const canvas = document.getElementById('c');
    const ctx = canvas.getContext('2d');
    const lapHud = document.getElementById('lap-hud');
    const posHud = document.getElementById('pos-hud');
    const scoreHud = document.getElementById('score-hud');
    const speedHud = document.getElementById('speed-hud');
    const endScreen = document.getElementById('end-screen');
    const endTitle = document.getElementById('end-title');
    const endSummary = document.getElementById('end-summary');
    const restartBtn = document.getElementById('restart-btn');

    const HORIZON_Y = 145;
    const LAP_DISTANCE = 4200; // Distância por volta
    const TOTAL_LAPS = 2;

    const keys = {};
    window.addEventListener('keydown', (e) => {
        if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
            e.preventDefault();
        }
        keys[e.key] = true;
    });
    window.addEventListener('keyup', (e) => {
        keys[e.key] = false;
    });

    const clouds = [
        { x: 90, y: 42, scale: 0.9, drift: 8 },
        { x: 310, y: 65, scale: 1.15, drift: 5 },
        { x: 560, y: 38, scale: 0.85, drift: 10 }
    ];

    let player = {};
    let competitors = [];
    let isFinished = false;
    let animId = null;
    let lastTime = performance.now();

    function createCompetitors() {
        return [
            {
                name: 'Relâmpago Vermelho',
                x: -0.45,
                progress: -180,
                speed: 375,
                baseSpeed: 375,
                body: '#ef4444',
                accent: '#fca5a5',
                wobblePhase: 0.4
            },
            {
                name: 'Trovão Azul',
                x: 0.42,
                progress: -340,
                speed: 355,
                baseSpeed: 355,
                body: '#3b82f6',
                accent: '#93c5fd',
                wobblePhase: 2.1
            },
            {
                name: 'Falcão Roxo',
                x: 0.0,
                progress: -500,
                speed: 340,
                baseSpeed: 340,
                body: '#a855f7',
                accent: '#d8b4fe',
                wobblePhase: 4.0
            }
        ];
    }

    function resetRace() {
        isFinished = false;
        endScreen.style.display = 'none';
        player = {
            name: 'Você',
            x: -0.15,
            progress: 0,
            speed: 240,
            steerVisual: 0,
            score: 0,
            body: '#facc15',
            accent: '#fef08a'
        };
        competitors = createCompetitors();
