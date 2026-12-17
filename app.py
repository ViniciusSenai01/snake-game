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
    * { box-sizing: border-box; user-select: none; margin: 0; padding: 0; }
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
        max-width: 680px;
        aspect-ratio: 16 / 10;
        background: #020617;
        border: 2px solid #334155;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
    }
    #gameover {
        position: absolute;
        inset: 0;
        background: rgba(2, 6, 23, 0.88);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 14px;
        text-align: center;
    }
    #gameover h1 { color: #f87171; font-size: 2rem; }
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
    <div id="gameover">
        <h1>Fim de Jogo</h1>
        <p>Placar final: <strong id="final-score">0</strong></p>
        <button id="restart">Reiniciar</button>
    </div>
</div>

<div class="hint">
    Setas <b>← / →</b> mudam de faixa e <b>↑ / ↓</b> aceleram ou freiam em 3D.
</div>

<script src="https://unpkg.com/three@0.128.0/build/three.min.js"></script>
<script>
    const wrap = document.getElementById('wrap');
    const scoreEl = document.getElementById('score');
    const speedEl = document.getElementById('speed');
    const gameoverEl = document.getElementById('gameover');
    const finalScoreEl = document.getElementById('final-score');
    const restartBtn = document.getElementById('restart');

    if (typeof THREE === 'undefined') {
        wrap.innerHTML = '<div style="padding:24px;text-align:center;color:#fca5a5;">Não foi possível carregar o Three.js neste ambiente.</div>';
    } else {
        const ROAD_W = 12;
        const LANES = [-3.8, 0, 3.8];

        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x0ea5e9);
        scene.fog = new THREE.Fog(0x0ea5e9, 40, 120);

        const camera = new THREE.PerspectiveCamera(65, wrap.clientWidth / wrap.clientHeight, 0.1, 150);
        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(wrap.clientWidth, wrap.clientHeight);
        wrap.insertBefore(renderer.domElement, gameoverEl);

        scene.add(new THREE.HemisphereLight(0xffffff, 0x334155, 0.95));
        const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
        dirLight.position.set(10, 20, 12);
        scene.add(dirLight);

        const grass = new THREE.Mesh(
            new THREE.PlaneGeometry(160, 200),
            new THREE.MeshLambertMaterial({ color: 0x15803d })
        );
        grass.rotation.x = -Math.PI / 2;
        grass.position.set(0, -0.02, -50);
        scene.add(grass);

        const road = new THREE.Mesh(
            new THREE.PlaneGeometry(ROAD_W, 200),
            new THREE.MeshLambertMaterial({ color: 0x1e293b })
        );
        road.rotation.x = -Math.PI / 2;
        road.position.set(0, 0, -50);
        scene.add(road);

        const stripes = [];
        const stripeGeo = new THREE.BoxGeometry(0.25, 0.04, 3);
        const stripeMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc });
        for (const lx of [-1.9, 1.9]) {
            for (let z = 10; z > -130; z -= 10) {
                const s = new THREE.Mesh(stripeGeo, stripeMat);
                s.position.set(lx, 0.02, z);
                scene.add(s);
                stripes.push(s);
            }
        }

        function makeCar(color) {
            const g = new THREE.Group();
            const body = new THREE.Mesh(
                new THREE.BoxGeometry(1.9, 0.7, 3.8),
                new THREE.MeshLambertMaterial({ color })
            );
            body.position.y = 0.65;
            g.add(body);

            const roof = new THREE.Mesh(
                new THREE.BoxGeometry(1.45, 0.5, 1.8),
                new THREE.MeshLambertMaterial({ color: 0xe2e8f0 })
            );
            roof.position.set(0, 1.2, -0.2);
            g.add(roof);
            return g;
        }

        const player = makeCar(0xfacc15);
        scene.add(player);

        let rivals = [];
        let playerX = 0;
        let speed = 18;
        let score = 0;
        let isOver = false;
        let lastTime = performance.now();
        const keys = {};
        const colors = [0xef4444, 0x3b82f6, 0xa855f7, 0xf97316];

        function spawnRival(zPos = -105) {
            const mesh = makeCar(colors[Math.floor(Math.random() * colors.length)]);
            mesh.position.set(LANES[Math.floor(Math.random() * LANES.length)], 0, zPos);
            scene.add(mesh);
            rivals.push({ mesh, speed: 12 + Math.random() * 8, passed: false });
        }

        function reset() {
            isOver = false;
            gameoverEl.style.display = 'none';
            playerX = 0;
            speed = 18;
            score = 0;
            player.position.set(0, 0, 0);
            rivals.forEach((r) => scene.remove(r.mesh));
            rivals = [];
            spawnRival(-35);
            spawnRival(-75);
            scoreEl.textContent = '0';
            speedEl.textContent = '1.0x';
            lastTime = performance.now();
            requestAnimationFrame(loop);
        }

        restartBtn.addEventListener('click', reset);
        window.addEventListener('keydown', (e) => {
            if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) e.preventDefault();
            keys[e.key] = true;
        });
        window.addEventListener('keyup', (e) => { keys[e.key] = false; });

        function loop(now) {
            if (isOver) return;
            const dt = Math.min(0.05, (now - lastTime) / 1000);
            lastTime = now;

            if (keys['ArrowUp']) speed = Math.min(45, speed + 25 * dt);
            else if (keys['ArrowDown']) speed = Math.max(8, speed - 30 * dt);
            else speed += (18 - speed) * 1.5 * dt;

            const dir = (keys['ArrowRight'] ? 1 : 0) - (keys['ArrowLeft'] ? 1 : 0);
            playerX = Math.max(-4.6, Math.min(4.6, playerX + dir * 11 * dt));
            player.position.x = playerX;
            player.rotation.y = -dir * 0.14;

            camera.position.set(playerX * 0.7, 5, 8.5);
            camera.lookAt(playerX * 0.7, 1.2, -12);

            for (const s of stripes) {
                s.position.z += speed * dt;
                if (s.position.z > 15) s.position.z -= 140;
            }

            for (let i = rivals.length - 1; i >= 0; i--) {
                const r = rivals[i];
                r.mesh.position.z += (speed - r.speed) * dt;
                if (!r.passed && r.mesh.position.z > 2) {
                    r.passed = true;
                    score += 1;
                    scoreEl.textContent = String(score);
                }
                if (Math.abs(player.position.x - r.mesh.position.x) < 1.7 && Math.abs(player.position.z - r.mesh.position.z) < 3.3) {
                    isOver = true;
                    finalScoreEl.textContent = String(score);
                    gameoverEl.style.display = 'flex';
                    renderer.render(scene, camera);
                    return;
                }
                if (r.mesh.position.z > 18 || r.mesh.position.z < -140) {
                    scene.remove(r.mesh);
                    rivals.splice(i, 1);
                    spawnRival(-105 - Math.random() * 25);
                }
            }

            speedEl.textContent = (speed / 18).toFixed(1) + 'x';
            renderer.render(scene, camera);
            requestAnimationFrame(loop);
        }

        reset();
    }
</script>
</body>
</html>"""

components.html(game_html, height=540, scrolling=False)
