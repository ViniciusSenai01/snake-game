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

<script src="[https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js](https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js)"></script>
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

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x334155, 0.9);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.85);
    dirLight.position.set(12, 24, 15);
    scene.add(dirLight);

    const groundGeo = new THREE.PlaneGeometry(180, 220);
    const groundMat = new THREE.MeshLambertMaterial({ color: 0x15803d });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(0, -0.02, -50);
    scene.add(ground);

    const roadGeo = new THREE.PlaneGeometry(ROAD_WIDTH, 220);
    const roadMat = new THREE.MeshLambertMaterial({ color: 0x1e293b });
    const road = new THREE.Mesh(roadGeo, roadMat);
    road.rotation.x = -Math.PI / 2;
    road.position.set(0, 0, -50);
    scene.add(road);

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
    }

    const borderGeo = new THREE.BoxGeometry(0.5, 0.4, 220);
    const borderMat = new THREE.MeshLambertMaterial({ color: 0xef4444 });
    const leftBorder = new THREE.Mesh(borderGeo, borderMat);
    leftBorder.position.set(-ROAD_WIDTH / 2 - 0.25, 0.2, -50);
    scene.add(leftBorder);

    const rightBorder = new THREE.Mesh(borderGeo, borderMat);
    rightBorder.position.set(ROAD_WIDTH / 2 + 0.25, 0.2, -50);
    scene.add(rightBorder);

    function createCar(bodyColor) {
        const car = new THREE.Group();

        const chassis = new THREE.Mesh(
            new THREE.BoxGeometry(1.9, 0.7, 3.8),
            new THREE.MeshLambertMaterial({ color: bodyColor })
        );
        chassis.position.y = 0.65;
        car.add(chassis);

        const cabin = new THREE.Mesh(
            new THREE.BoxGeometry(1.5, 0.55, 1.9),
            new THREE.MeshLambertMaterial({ color: 0xe2e8f0 })
        );
        cabin.position.set(0, 1.22, -0.2);
        car.add(cabin);

        const wheelGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.35, 16);
        wheelGeo.rotateZ(Math.PI / 2);
        const wheelMat = new THREE.MeshLambertMaterial({ color: 0x090d16 });

        const wheelCoords = [
            [-1.02, 0.42, 1.2],
            [1.02, 0.42, 1.2],
            [-1.02, 0.42, -1.2],
            [1.02, 0.42, -1.2]
        ];
        wheelCoords.forEach(([wx, wy, wz]) => {
            const w = new THREE.Mesh(wheelGeo, wheelMat);
            w.position.set(wx, wy, wz);
            car.add(w);
        });

        return car;
    }

    const playerCar = createCar(0xfacc15);
    scene.add(playerCar);

    const rivalColors = [0xef4444, 0x3b82f6, 0xa855f7, 0xf97316, 0x10b981];
    let rivals = [];

    function spawnRival() {
        const color = rivalColors[Math.floor(Math.random() * rivalColors.length)];
        const mesh = createCar(color);
        const lane = LANE_X[Math.floor(Math.random() * LANE_X.length)];
        mesh.position.set(lane, 0, -110 - Math.random() * 35);
        scene.add(mesh);
        rivals.push({
            mesh,
            speed: 14 + Math.random() * 10,
            passed: false
        });
    }

    const keys = {};
    window.addEventListener('keydown', (e) => {
        if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
            e.preventDefault();
        }
        keys[e.key] = true;
        if ((e.key === 'r' || e.key === 'R') && isGameOver) {
            resetGame();
        }
    });
    window.addEventListener('keyup', (e) => {
        keys[e.key] = false;
    });

    window.addEventListener('resize', () => {
        if (!wrap.clientWidth || !wrap.clientHeight) return;
        camera.aspect = wrap.clientWidth / wrap.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    });

    let playerX = 0;
    let velocityZ = 18;
    let score = 0;
    let distance = 0;
    let isGameOver = false;
    let lastTime = performance.now();

    function resetGame() {
        isGameOver = false;
        overlay.style.display = 'none';
        playerX = 0;
        velocityZ = 18;
        score = 0;
        distance = 0;
        playerCar.position.set(0, 0, 0);
        playerCar.rotation.y = 0;

        rivals.forEach((r) => scene.remove(r.mesh));
        rivals = [];
        for (let i = 0; i < 4; i++) {
            spawnRival();
            rivals[i].mesh.position.z = -35 - i * 28;
        }
        lastTime = performance.now();
        requestAnimationFrame(loop);
    }

    restartBtn.addEventListener('click', resetGame);

    function checkCollision(a, b) {
        return (
            Math.abs(a.position.x - b.position.x) < 1.75 &&
            Math.abs(a.position.z - b.position.z) < 3.4
        );
    }

    function endGame() {
        isGameOver = true;
        finalScoreEl.textContent = score;
        overlay.style.display = 'flex';
    }

    function loop(now) {
        if (isGameOver) return;
        const dt = Math.min(0.05, (now - lastTime) / 1000);
        lastTime = now;

        if (keys['ArrowUp']) {
            velocityZ = Math.min(58, velocityZ + 28 * dt);
        } else if (keys['ArrowDown']) {
            velocityZ = Math.max(6, velocityZ - 34 * dt);
        } else {
            const targetCruise = Math.min(42, 18 + distance * 0.015);
            velocityZ += (targetCruise - velocityZ) * 1.5 * dt;
        }

        let steer = 0;
        if (keys['ArrowLeft']) steer -= 1;
        if (keys['ArrowRight']) steer += 1;

        playerX += steer * 11.5 * dt;
        const maxOffset = ROAD_WIDTH / 2 - 1.25;
        playerX = Math.max(-maxOffset, Math.min(maxOffset, playerX));

        playerCar.position.x = playerX;
        playerCar.rotation.y = -steer * 0.14;

        camera.position.set(playerX * 0.75, 5.2, 8.5);
        camera.lookAt(playerX * 0.75, 1.3, -12);

        for (const stripe of laneStripes) {
            stripe.position.z += velocityZ * dt;
            if (stripe.position.z > 15) {
                stripe.position.z -= 150;
            }
        }

        const deltaDist = velocityZ * dt;
        distance += deltaDist;
        score += Math.floor(deltaDist * 0.4);

        for (let i = rivals.length - 1; i >= 0; i--) {
            const r = rivals[i];
            const relSpeed = (velocityZ - r.speed) * dt;
            r.mesh.position.z += relSpeed;

            if (!r.passed && r.mesh.position.z > playerCar.position.z + 2) {
                r.passed = true;
                score += 10;
            }

            if (checkCollision(playerCar, r.mesh)) {
                endGame();
                renderer.render(scene, camera);
                return;
            }

            if (r.mesh.position.z > 20 || r.mesh.position.z < -160) {
                scene.remove(r.mesh);
                rivals.splice(i, 1);
                spawnRival();
            }
        }

        scoreEl.textContent = score;
        distanceEl.textContent = `${Math.floor(distance)} m`;
        speedEl.textContent = `${Math.round(velocityZ * 3.2)} km/h`;

        renderer.render(scene, camera);
        requestAnimationFrame(loop);
    }

    resetGame();
</script>
</body>
</html>"""

components.html(game_html, height=560, scrolling=False)
