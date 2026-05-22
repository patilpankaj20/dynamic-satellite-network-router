#!/usr/bin/env python3
"""
LEO Satellite Network Operations Center - Interactive Web Application.

Serves a FastAPI backend and a premium, responsive glassmorphic web dashboard
featuring a custom click-and-drag 3D orbital projection Canvas, time-scrubbing sliders,
and real-time shortest-path dynamic routing visualizations.
"""

import sys
import math
from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

# Add current folder to path to import math parameters
sys.path.insert(0, str(Path(__file__).resolve().parent))
import satellite_mcp

app = FastAPI(title="LEO Satellite Network Operations Center")

@app.get("/api/telemetry")
def get_telemetry(
    t: float = 100.0,
    source: str = "London",
    target: str = "New York",
    max_gs_range: float = 2000.0,
    max_ss_range: float = 2500.0
):
    """Calculates active constellation state, Dijkstra route, and Doppler shifts."""
    try:
        nodes = satellite_mcp.get_node_positions(t)
        route_res = satellite_mcp.find_shortest_path(t, source, target, max_gs_range, max_ss_range)
        path = route_res["path"]
        total_latency = route_res["total_latency_ms"]
        
        # Calculate Doppler shifts for the active hops on a 10.0 GHz link
        doppler_hops = []
        max_doppler = 0.0
        for i in range(len(path) - 1):
            n1 = path[i]
            n2 = path[i+1]
            p1 = nodes[n1]["pos"]
            v1 = nodes[n1]["vel"]
            p2 = nodes[n2]["pos"]
            v2 = nodes[n2]["vel"]
            shift = satellite_mcp.calculate_doppler_shift(p1, v1, p2, v2, 1.0e10)
            doppler_hops.append({
                "from": n1,
                "to": n2,
                "shift_hz": shift
            })
            if abs(shift) > max_doppler:
                max_doppler = abs(shift)
                
        return JSONResponse({
            "status": "success",
            "nodes": nodes,
            "path": path,
            "total_latency_ms": total_latency,
            "hops": len(path) - 1,
            "doppler_hops": doppler_hops,
            "max_doppler_hz": max_doppler
        })
    except Exception as e:
        # Fallback in case orbits separate and no routing path physically exists
        return JSONResponse({
            "status": "no_route",
            "nodes": satellite_mcp.get_node_positions(t),
            "error": str(e)
        }, status_code=200)


@app.get("/", response_class=HTMLResponse)
def index():
    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LEO Constellation Network Operations Center</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #030712;
            --panel-bg: rgba(13, 21, 39, 0.45);
            --border-color: rgba(255, 255, 255, 0.08);
            --primary: #4facfe;
            --primary-glow: rgba(79, 172, 254, 0.35);
            --secondary: #00f2fe;
            --secondary-glow: rgba(0, 242, 254, 0.35);
            --accent-green: #10b981;
            --accent-red: #ef4444;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg-color);
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(13, 21, 39, 0.7) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(20, 30, 55, 0.6) 0%, transparent 40%);
            color: var(--text-main);
            min-height: 100vh;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
        }

        header {
            padding: 1.5rem 2rem;
            border-bottom: 1px solid var(--border-color);
            background: rgba(3, 7, 18, 0.8);
            backdrop-filter: blur(10px);
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 10;
        }

        .logo-section h1 {
            font-size: 1.6rem;
            font-weight: 800;
            letter-spacing: 0.5px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .logo-section p {
            font-size: 0.8rem;
            color: var(--text-muted);
            margin-top: 0.2rem;
        }

        .status-badge {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: rgba(16, 185, 129, 0.1);
            border: 1px solid rgba(16, 185, 129, 0.2);
            padding: 0.4rem 0.8rem;
            border-radius: 9999px;
            font-size: 0.85rem;
            color: var(--accent-green);
            font-weight: 600;
        }

        .status-pulse {
            width: 8px;
            height: 8px;
            background: var(--accent-green);
            border-radius: 50%;
            animation: pulse 1.8s infinite;
        }

        @keyframes pulse {
            0% { transform: scale(0.9); opacity: 0.6; }
            50% { transform: scale(1.3); opacity: 1; box-shadow: 0 0 10px var(--accent-green); }
            100% { transform: scale(0.9); opacity: 0.6; }
        }

        main {
            flex: 1;
            padding: 2rem;
            display: grid;
            grid-template-columns: 1fr 450px;
            gap: 2rem;
            max-width: 1800px;
            margin: 0 auto;
            width: 100%;
        }

        .visualization-card {
            background: var(--panel-bg);
            border: 1px solid var(--border-color);
            border-radius: 20px;
            backdrop-filter: blur(16px);
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            position: relative;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4);
            min-height: 550px;
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }

        .card-title {
            font-size: 1.15rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #fff;
        }

        .help-tooltip {
            font-size: 0.8rem;
            color: var(--text-muted);
            background: rgba(255, 255, 255, 0.05);
            padding: 0.3rem 0.6rem;
            border-radius: 6px;
        }

        .canvas-container {
            flex: 1;
            position: relative;
            border-radius: 12px;
            overflow: hidden;
            background: radial-gradient(circle at center, #070e1e 0%, #02050b 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            cursor: grab;
        }

        .canvas-container:active {
            cursor: grabbing;
        }

        canvas {
            display: block;
        }

        .controls-panel {
            margin-top: 1.5rem;
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            padding: 1.25rem;
            border-radius: 12px;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }

        .control-row {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }

        .control-label {
            display: flex;
            justify-content: space-between;
            font-size: 0.85rem;
            color: var(--text-muted);
            font-weight: 500;
        }

        .control-value {
            color: var(--primary);
            font-family: 'JetBrains Mono', monospace;
            font-weight: bold;
        }

        .slider-wrapper {
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        input[type="range"] {
            flex: 1;
            height: 6px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 3px;
            outline: none;
            -webkit-appearance: none;
        }

        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: var(--primary);
            box-shadow: 0 0 10px var(--primary-glow);
            cursor: pointer;
            transition: transform 0.1s;
        }

        input[type="range"]::-webkit-slider-thumb:hover {
            transform: scale(1.2);
        }

        .btn {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            color: #fff;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            cursor: pointer;
            font-family: inherit;
            font-size: 0.85rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            transition: all 0.2s;
        }

        .btn:hover {
            background: var(--primary);
            border-color: var(--primary);
            box-shadow: 0 0 15px var(--primary-glow);
        }

        .btn.active {
            background: var(--accent-red);
            border-color: var(--accent-red);
            box-shadow: 0 0 15px rgba(239, 68, 68, 0.4);
        }

        .sidebar {
            display: flex;
            flex-direction: column;
            gap: 2rem;
        }

        .panel-card {
            background: var(--panel-bg);
            border: 1px solid var(--border-color);
            border-radius: 20px;
            backdrop-filter: blur(16px);
            padding: 1.5rem;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4);
        }

        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1rem;
        }

        .metric-tile {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            padding: 1rem;
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }

        .metric-title {
            font-size: 0.75rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .metric-value {
            font-size: 1.3rem;
            font-weight: 800;
            color: #fff;
            font-family: 'JetBrains Mono', monospace;
        }

        .metric-value.highlight {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .route-path-container {
            margin-top: 1rem;
            background: rgba(255, 255, 255, 0.01);
            border: 1px solid rgba(255, 255, 255, 0.04);
            border-radius: 12px;
            padding: 1rem;
        }

        .timeline {
            display: flex;
            flex-direction: column;
            gap: 1rem;
            position: relative;
            padding-left: 1.25rem;
            margin-top: 0.5rem;
        }

        .timeline::before {
            content: '';
            position: absolute;
            left: 4px;
            top: 6px;
            bottom: 6px;
            width: 2px;
            background: linear-gradient(to bottom, var(--accent-green), var(--primary), var(--accent-red));
        }

        .timeline-node {
            position: relative;
            font-size: 0.9rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .timeline-node::before {
            content: '';
            position: absolute;
            left: -19px;
            top: 5px;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: var(--bg-color);
            border: 2.5px solid var(--primary);
            box-shadow: 0 0 8px var(--primary-glow);
        }

        .timeline-node.start::before {
            border-color: var(--accent-green);
            box-shadow: 0 0 8px rgba(16, 185, 129, 0.5);
        }

        .timeline-node.end::before {
            border-color: var(--accent-red);
            box-shadow: 0 0 8px rgba(239, 68, 68, 0.5);
        }

        .node-name {
            font-weight: 600;
        }

        .node-type {
            font-size: 0.75rem;
            color: var(--text-muted);
            background: rgba(255, 255, 255, 0.05);
            padding: 0.1rem 0.4rem;
            border-radius: 4px;
        }

        .doppler-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 0.75rem;
            font-size: 0.85rem;
        }

        .doppler-table th {
            text-align: left;
            color: var(--text-muted);
            font-weight: 500;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        }

        .doppler-table td {
            padding: 0.5rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.04);
            font-family: 'JetBrains Mono', monospace;
        }

        .doppler-table tr:last-child td {
            border-bottom: none;
        }

        .positive-shift { color: var(--accent-green); }
        .negative-shift { color: var(--accent-red); }

        .settings-grid {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }

        .alert-box {
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid rgba(239, 68, 68, 0.2);
            color: #fca5a5;
            padding: 0.75rem;
            border-radius: 8px;
            font-size: 0.85rem;
            line-height: 1.4;
            display: none;
        }

        footer {
            padding: 1.5rem;
            text-align: center;
            font-size: 0.8rem;
            color: var(--text-muted);
            border-top: 1px solid var(--border-color);
            background: rgba(3, 7, 18, 0.5);
            margin-top: auto;
        }
    </style>
</head>
<body>

    <header>
        <div class="logo-section">
            <h1>🛰️ LEO-NET OPS</h1>
            <p>Low Earth Orbit Constellation Network Operations Center</p>
        </div>
        <div class="status-badge">
            <span class="status-pulse"></span>
            LIVE LINK TELEMETRY
        </div>
    </header>

    <main>
        <!-- Simulation & 3D Visualization -->
        <div class="visualization-card">
            <div class="card-header">
                <div class="card-title">🌐 3D ORBITAL ROUTING GRAPH</div>
                <div class="help-tooltip">🖱️ Click & Drag to Rotate Globe</div>
            </div>

            <div class="canvas-container" id="canvas-wrapper">
                <canvas id="orbit-canvas"></canvas>
            </div>

            <!-- Dashboard scrubbers -->
            <div class="controls-panel">
                <div class="control-row">
                    <div class="control-label">
                        <span>SIMULATION TIME CONTROL</span>
                        <span class="control-value" id="t-val">100.0s</span>
                    </div>
                    <div class="slider-wrapper">
                        <button class="btn" id="play-btn">▶ PLAY</button>
                        <input type="range" id="t-slider" min="0" max="1000" step="5" value="100">
                    </div>
                </div>
            </div>
        </div>

        <!-- Sidebar analytics & indicators -->
        <div class="sidebar">
            <!-- Telemetry Overview -->
            <div class="panel-card">
                <div class="card-title">📊 ROUTE PERFORMANCE METRICS</div>
                <br>
                <div class="metrics-grid">
                    <div class="metric-tile">
                        <span class="metric-title">Link Latency</span>
                        <span class="metric-value highlight" id="metric-latency">0.00 ms</span>
                    </div>
                    <div class="metric-tile">
                        <span class="metric-title">Path Hops</span>
                        <span class="metric-value" id="metric-hops">0 hops</span>
                    </div>
                    <div class="metric-tile" style="grid-column: span 2">
                        <span class="metric-title">Max Doppler Shift (10GHz)</span>
                        <span class="metric-value" id="metric-doppler">0.00 Hz</span>
                    </div>
                </div>

                <div class="alert-box" id="no-route-alert">
                    ⚠️ <strong>Routing Blackout:</strong> Earth bulk-blockage or range limits have isolated the stations. No line-of-sight route exists.
                </div>
            </div>

            <!-- Path Breakdown -->
            <div class="panel-card" style="flex: 1; display: flex; flex-direction: column;">
                <div class="card-title">⚓ ROUTE PATH TELEMETRY LOGS</div>
                <div class="route-path-container" style="flex: 1; overflow-y: auto;">
                    <div class="timeline" id="nodes-timeline">
                        <!-- Filled dynamically -->
                    </div>
                </div>
            </div>

            <!-- Doppler Metrics -->
            <div class="panel-card">
                <div class="card-title">📈 DOPPLER FREQUENCY SHIFTS</div>
                <table class="doppler-table">
                    <thead>
                        <tr>
                            <th>Link Hops</th>
                            <th style="text-align: right;">Doppler Shift (Hz)</th>
                        </tr>
                    </thead>
                    <tbody id="doppler-rows">
                        <!-- Filled dynamically -->
                    </tbody>
                </table>
            </div>

            <!-- Configuration -->
            <div class="panel-card">
                <div class="card-title">⚙️ LINK THRESHOLDS</div>
                <br>
                <div class="settings-grid">
                    <div class="control-row">
                        <div class="control-label">
                            <span>Ground-to-Space Limit</span>
                            <span class="control-value" id="gs-val">2000 km</span>
                        </div>
                        <input type="range" id="gs-slider" min="1500" max="3000" step="50" value="2000">
                    </div>
                    <div class="control-row">
                        <div class="control-label">
                            <span>Space-to-Space Limit</span>
                            <span class="control-value" id="ss-val">2500 km</span>
                        </div>
                        <input type="range" id="ss-slider" min="2000" max="3500" step="50" value="2500">
                    </div>
                </div>
            </div>
        </div>
    </main>

    <footer>
        LEO Satellite Constellation Network Operations Center V5 • Developed with Advanced Physics & Graph Algorithms
    </footer>

    <script>
        const canvas = document.getElementById('orbit-canvas');
        const ctx = canvas.getContext('2d');
        const wrapper = document.getElementById('canvas-wrapper');

        // Settings & state
        let simTime = 100.0;
        let maxGsRange = 2000.0;
        let maxSsRange = 2500.0;
        let isPlaying = false;
        let playInterval = null;

        // Orbit rotation controls
        let angleX = -0.3;
        let angleY = 0.5;
        let isDragging = false;
        let previousMousePosition = { x: 0, y: 0 };

        // API Cache data
        let telemetryData = null;

        // Resize Canvas dynamically
        function resizeCanvas() {
            canvas.width = wrapper.clientWidth;
            canvas.height = wrapper.clientHeight;
            draw();
        }
        window.addEventListener('resize', resizeCanvas);
        setTimeout(resizeCanvas, 100);

        // Click and Drag controls
        wrapper.addEventListener('mousedown', (e) => {
            isDragging = true;
            previousMousePosition = { x: e.clientX, y: e.clientY };
        });

        window.addEventListener('mouseup', () => {
            isDragging = false;
        });

        wrapper.addEventListener('mousemove', (e) => {
            if (!isDragging) return;
            const deltaX = e.clientX - previousMousePosition.x;
            const deltaY = e.clientY - previousMousePosition.y;

            angleY += deltaX * 0.007;
            angleX += deltaY * 0.007;

            // Limit latitude flip
            angleX = Math.max(-Math.PI/2 + 0.1, Math.min(Math.PI/2 - 0.1, angleX));

            previousMousePosition = { x: e.clientX, y: e.clientY };
            draw();
        });

        // Sliders & inputs
        const tSlider = document.getElementById('t-slider');
        const tVal = document.getElementById('t-val');
        const gsSlider = document.getElementById('gs-slider');
        const gsVal = document.getElementById('gs-val');
        const ssSlider = document.getElementById('ss-slider');
        const ssVal = document.getElementById('ss-val');
        const playBtn = document.getElementById('play-btn');

        tSlider.addEventListener('input', (e) => {
            simTime = parseFloat(e.target.value);
            tVal.textContent = simTime.toFixed(1) + 's';
            fetchTelemetry();
        });

        gsSlider.addEventListener('input', (e) => {
            maxGsRange = parseFloat(e.target.value);
            gsVal.textContent = maxGsRange + ' km';
            fetchTelemetry();
        });

        ssSlider.addEventListener('input', (e) => {
            maxSsRange = parseFloat(e.target.value);
            ssVal.textContent = maxSsRange + ' km';
            fetchTelemetry();
        });

        // Auto-play interval
        playBtn.addEventListener('click', () => {
            if (isPlaying) {
                isPlaying = false;
                playBtn.textContent = '▶ PLAY';
                playBtn.classList.remove('active');
                clearInterval(playInterval);
            } else {
                isPlaying = true;
                playBtn.textContent = '⏸ PAUSE';
                playBtn.classList.add('active');
                playInterval = setInterval(() => {
                    simTime = (simTime + 5) % 1000;
                    tSlider.value = simTime;
                    tVal.textContent = simTime.toFixed(1) + 's';
                    fetchTelemetry();
                }, 200);
            }
        });

        // 3D Matrix Projection math
        function project(x, y, z) {
            // Rotate around Y axis
            let x1 = x * Math.cos(angleY) - z * Math.sin(angleY);
            let z1 = x * Math.sin(angleY) + z * Math.cos(angleY);
            
            // Rotate around X axis
            let y2 = y * Math.cos(angleX) - z1 * Math.sin(angleX);
            let z2 = y * Math.sin(angleX) + z1 * Math.cos(angleX);
            
            // Projection scaling
            const scale = (canvas.width / 2) * 0.78 / 7200;
            const px = canvas.width / 2 + x1 * scale;
            const py = canvas.height / 2 - y2 * scale; // Invert Y
            return { x: px, y: py, z: z2 };
        }

        // Fetch Constellation routing analytics
        async function fetchTelemetry() {
            try {
                const res = await fetch(`/api/telemetry?t=${simTime}&max_gs_range=${maxGsRange}&max_ss_range=${maxSsRange}`);
                telemetryData = await res.json();
                updateUI();
                draw();
            } catch (err) {
                console.error("Telemetry fetch failed:", err);
            }
        }

        function updateUI() {
            const noRouteAlert = document.getElementById('no-route-alert');
            const latencyEl = document.getElementById('metric-latency');
            const hopsEl = document.getElementById('metric-hops');
            const dopplerEl = document.getElementById('metric-doppler');
            const timeline = document.getElementById('nodes-timeline');
            const dopplerRows = document.getElementById('doppler-rows');

            timeline.innerHTML = '';
            dopplerRows.innerHTML = '';

            if (telemetryData.status === 'no_route') {
                noRouteAlert.style.display = 'block';
                latencyEl.textContent = 'N/A';
                hopsEl.textContent = 'N/A';
                dopplerEl.textContent = 'N/A';
                
                // Draw simple timeline showing disconnected stations
                timeline.innerHTML = `
                    <div class="timeline-node start">
                        <span class="node-name">London</span>
                        <span class="node-type">DISCONNECTED</span>
                    </div>
                    <div class="timeline-node end">
                        <span class="node-name">New York</span>
                        <span class="node-type">DISCONNECTED</span>
                    </div>
                `;
                return;
            }

            noRouteAlert.style.display = 'none';
            latencyEl.textContent = telemetryData.total_latency_ms.toFixed(4) + ' ms';
            hopsEl.textContent = telemetryData.hops + (telemetryData.hops === 1 ? ' hop' : ' hops');
            dopplerEl.textContent = telemetryData.max_doppler_hz.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' Hz';

            // Generate active timeline hops
            telemetryData.path.forEach((node, index) => {
                const isStart = index === 0;
                const isEnd = index === telemetryData.path.length - 1;
                const type = isStart || isEnd ? "GROUND" : "SATELLITE";
                const classStr = isStart ? "start" : (isEnd ? "end" : "");

                timeline.innerHTML += `
                    <div class="timeline-node ${classStr}">
                        <span class="node-name">${node}</span>
                        <span class="node-type">${type}</span>
                    </div>
                `;
            });

            // Generate Doppler Shift Table Hops
            telemetryData.doppler_hops.forEach(hop => {
                const val = hop.shift_hz;
                const valClass = val > 0 ? "positive-shift" : (val < 0 ? "negative-shift" : "");
                const sign = val > 0 ? "+" : "";

                dopplerRows.innerHTML += `
                    <tr>
                        <td style="color: #fff; font-weight: 500;">${hop.from} ➜ ${hop.to}</td>
                        <td class="${valClass}" style="text-align: right; font-weight: bold;">
                            ${sign}${val.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})} Hz
                        </td>
                    </tr>
                `;
            });
        }

        // Draw 3D Globe Projection
        function draw() {
            if (!ctx || !canvas) return;
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            if (!telemetryData) return;

            const nodes = telemetryData.nodes;
            const path = telemetryData.path || [];

            // Draw starfield backdrop in canvas
            ctx.fillStyle = "rgba(255,255,255,0.06)";
            for (let i = 0; i < 40; i++) {
                let starX = (Math.sin(i * 9123) * 0.5 + 0.5) * canvas.width;
                let starY = (Math.cos(i * 3284) * 0.5 + 0.5) * canvas.height;
                ctx.fillRect(starX, starY, 1.5, 1.5);
            }

            // 1. Draw Earth Grid lines (Latitude and Longitude)
            ctx.lineWidth = 1;
            const earthRadius = 6371;

            // Draw Earth bounding circle
            ctx.beginPath();
            ctx.arc(canvas.width / 2, canvas.height / 2, earthRadius * (canvas.width / 2) * 0.78 / 7200, 0, 2 * Math.PI);
            ctx.fillStyle = 'rgba(7, 18, 41, 0.5)';
            ctx.fill();
            ctx.strokeStyle = 'rgba(79, 172, 254, 0.25)';
            ctx.stroke();

            // Longitudes
            for (let lon = 0; lon < 360; lon += 30) {
                ctx.beginPath();
                ctx.strokeStyle = 'rgba(79, 172, 254, 0.08)';
                for (let lat = -90; lat <= 90; lat += 5) {
                    const latRad = lat * Math.PI / 180;
                    const lonRad = lon * Math.PI / 180;
                    const x = earthRadius * Math.cos(latRad) * Math.cos(lonRad);
                    const y = earthRadius * Math.cos(latRad) * Math.sin(lonRad);
                    const z = earthRadius * Math.sin(latRad);
                    
                    const proj = project(x, y, z);
                    if (lat === -90) ctx.moveTo(proj.x, proj.y);
                    else ctx.lineTo(proj.x, proj.y);
                }
                ctx.stroke();
            }

            // Latitudes
            for (let lat = -60; lat <= 60; lat += 20) {
                ctx.beginPath();
                ctx.strokeStyle = 'rgba(79, 172, 254, 0.08)';
                for (let lon = 0; lon <= 360; lon += 10) {
                    const latRad = lat * Math.PI / 180;
                    const lonRad = lon * Math.PI / 180;
                    const x = earthRadius * Math.cos(latRad) * Math.cos(lonRad);
                    const y = earthRadius * Math.cos(latRad) * Math.sin(lonRad);
                    const z = earthRadius * Math.sin(latRad);
                    
                    const proj = project(x, y, z);
                    if (lon === 0) ctx.moveTo(proj.x, proj.y);
                    else ctx.lineTo(proj.x, proj.y);
                }
                ctx.stroke();
            }

            // 2. Draw all non-active orbital links (Space-to-Space constellation meshes)
            ctx.lineWidth = 0.5;
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.04)';
            const nodeNames = Object.keys(nodes);
            for (let i = 0; i < nodeNames.length; i++) {
                for (let j = i + 1; j < nodeNames.length; j++) {
                    const name1 = nodeNames[i];
                    const name2 = nodeNames[j];
                    const n1 = nodes[name1];
                    const n2 = nodes[name2];
                    if (n1.type === 'ground' && n2.type === 'ground') continue;
                    
                    // Simple range check to draw light connections
                    const dx = n2.pos[0] - n1.pos[0];
                    const dy = n2.pos[1] - n1.pos[1];
                    const dz = n2.pos[2] - n1.pos[2];
                    const dist = Math.sqrt(dx*dx + dy*dy + dz*dz);
                    
                    const limit = (n1.type === 'ground' || n2.type === 'ground') ? maxGsRange : maxSsRange;
                    if (dist <= limit) {
                        const p1 = project(...n1.pos);
                        const p2 = project(...n2.pos);
                        
                        // Only draw if physically visible (front of Earth)
                        if (p1.z >= -500 && p2.z >= -500) {
                            ctx.beginPath();
                            ctx.moveTo(p1.x, p1.y);
                            ctx.lineTo(p2.x, p2.y);
                            ctx.stroke();
                        }
                    }
                }
            }

            // 3. Highlight the optimal routing path link hops
            if (path.length > 1) {
                ctx.lineWidth = 3.5;
                ctx.strokeStyle = 'var(--secondary)';
                ctx.shadowColor = 'var(--secondary-glow)';
                ctx.shadowBlur = 10;
                ctx.beginPath();

                path.forEach((nodeName, index) => {
                    const node = nodes[nodeName];
                    if (node) {
                        const proj = project(...node.pos);
                        if (index === 0) ctx.moveTo(proj.x, proj.y);
                        else ctx.lineTo(proj.x, proj.y);
                    }
                });
                ctx.stroke();
                ctx.shadowBlur = 0; // Reset glow
            }

            // 4. Draw node points (Satellites & Ground terminals)
            nodeNames.forEach(name => {
                const node = nodes[name];
                const proj = project(...node.pos);

                // Check if node lies on active path
                const isActive = path.includes(name);

                if (node.type === 'ground') {
                    // Draw Ground Station Terminals
                    ctx.fillStyle = name === 'London' ? 'var(--accent-green)' : 'var(--accent-red)';
                    ctx.beginPath();
                    ctx.arc(proj.x, proj.y, 6.5, 0, 2 * Math.PI);
                    ctx.fill();
                    ctx.strokeStyle = '#fff';
                    ctx.lineWidth = 1.5;
                    ctx.stroke();

                    // Radar pulse effect for active ground stations
                    ctx.beginPath();
                    ctx.arc(proj.x, proj.y, 14 + Math.sin(Date.now() / 150) * 4, 0, 2*Math.PI);
                    ctx.strokeStyle = name === 'London' ? 'rgba(16, 185, 129, 0.35)' : 'rgba(239, 68, 68, 0.35)';
                    ctx.lineWidth = 1;
                    ctx.stroke();

                    // Ground Station labels
                    ctx.fillStyle = '#fff';
                    ctx.font = 'bold 11px Outfit';
                    ctx.fillText(name, proj.x + 10, proj.y + 4);
                } else {
                    // Draw Spacecraft Satellites
                    const isVisible = proj.z >= -500;
                    ctx.fillStyle = isActive ? 'var(--secondary)' : (isVisible ? 'rgba(79, 172, 254, 0.8)' : 'rgba(79, 172, 254, 0.2)');
                    
                    ctx.beginPath();
                    ctx.arc(proj.x, proj.y, isActive ? 5 : 3, 0, 2 * Math.PI);
                    ctx.fill();

                    if (isActive) {
                        ctx.shadowColor = 'var(--secondary)';
                        ctx.shadowBlur = 8;
                        ctx.strokeStyle = '#fff';
                        ctx.lineWidth = 1;
                        ctx.stroke();
                        ctx.shadowBlur = 0;

                        // Satellite active name label
                        ctx.fillStyle = '#fff';
                        ctx.font = 'bold 10px JetBrains Mono';
                        ctx.fillText(name, proj.x + 8, proj.y - 4);
                    }
                }
            });
        }

        // Trigger initial API call
        fetchTelemetry();

        // Subtle animation refresh for radar ripples
        setInterval(draw, 100);
    </script>
</body>
</html>
    """
    return html_content


if __name__ == "__main__":
    print("═" * 78)
    print("🚀 Starting LEO Satellite Operations Center Web Server")
    print("👉 URL: http://localhost:8200/")
    print("═" * 78)
    uvicorn.run("satellite_web:app", host="0.0.0.0", port=8200, reload=False)
