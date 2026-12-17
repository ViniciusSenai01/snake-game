import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Corrida 3D",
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
            max-width: 740px;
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
        max-width: 680px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 18px;
        background: #0f172a;
        border: 2px solid #1e293b;
        border-bottom: none;
        border-radius: 12px 12px 0 0;
        font-weight: 700;
    }
    .stat {
        background: #1e293b;
        padding: 6px 12px;
        border-radius: 8px;
        color: #38bdf8;
    }
    #viewport-wrap {
        position: relative;
        width: 100%;
        max-width: 680px;
        aspect-ratio: 16 / 10;
        background: #020617;
        border: 2px solid #1e293b;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
    }
    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 6, 23, 0.86);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 14px;
        text-align: center;
    }
    #overlay h1 {
        color: #f87171;
        font-size: 2rem;
    }
    #overlay p {
        font-size: 1.15rem;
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
    .controls-hint {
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
    <div>Distância: <span id="distance" class="stat">0 m</span></div>
    <div>Vel.: <span id="speed" class="stat">0 km/h</span></div>
</div>

<div id="viewport-wrap">
    <div id="overlay">
        <h1>Fim de Jogo</h1>
        <p>Pontuação final: <strong id="final-score">0</strong></p>
        <button id="restart-btn">Reiniciar Corrida</button>
    </div>
</div>

<div class="controls-hint">
    Use as <b>setas do teclado</b> (<b>↑</b> Acelerar, <b>↓</b> Frear, <b>← / →</b> Virar). Desvie dos carros na pista!
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
    const wrap = document.getElementById('viewport-wrap');
    const scoreEl = document.getElementById('score');
    const distanceEl = document.getElementById('distance');
    const speedEl = document.getElementById('speed');
    const overlay = document.getElementById('overlay');
    const finalScoreEl = document.getElementById('final-score');
    const restartBtn = document.getElementById('restart-btn');

    const ROAD_WIDTH = 12;
    const LANE_X = [-3.8, 0, 3.8];

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0ea5e9);
    scene.fog = new THREE.Fog(0x0ea5e9, 45, 130);

    const camera = new THREE.PerspectiveCamera(
        65,
        wrap.clientWidth / wrap.clientHeight,
        0.1,
        160
    );

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    wrap.appendChild(renderer.domElement);

    // Iluminação
    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x334155, 0.9);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.85);
    dirLight.position.set(12, 24, 15);
    scene.add(dirLight);

    // Chão gramado
    const groundGeo = new THREE.PlaneGeometry(180, 220);
    const groundMat = new THREE.MeshLambertMaterial({ color: 0x15803d });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(0, -0.02, -50);
    scene.add(ground);

    // Pista de asfalto
    const roadGeo = new THREE.PlaneGeometry(ROAD_WIDTH, 220);
    const roadMat = new THREE.MeshLambertMaterial({ color: 0x1e293b });
    const road = new THREE.Mesh(roadGeo, roadMat);
    road.rotation.x = -Math.PI / 2;
    road.position.set(0, 0, -50);
    scene.add(road);

    // Faixas tracejadas animadas
    const laneStripes = [];
    const stripeGeo = new THREE.BoxGeometry(0.25, 0.04, 3.2);
    const stripeMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc });

    for (const lx of [-1.9, 1.9]) {
        for (let z = 10; z > -140; z -= 10) {
            const stripe = new THREE.Mesh(stripeGeo, stripeMat);
            stripe.position.set(lx, 0.02, z);
            scene.add(stripe);
            laneStripes.push(stripe);
        }
    } #

    // Bordas laterais da pista
    const borderGeo = new
