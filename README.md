# 🛰️ LEO Satellite Constellation Network Router & Operations Center

An advanced, high-fidelity multi-step agentic system driven by **Model Context Protocol (MCP)** that models terrestrial terminals in **London** and **New York**, handles orbital mechanics for a dense **54-satellite Low Earth Orbit (LEO) Constellation** (3 planes, 18 satellites per plane at 550 km altitude), performs 3D vector-sphere line-of-sight obstruction checking, solves Dijkstra network routing, and computes relative-velocity Doppler shift telemetry.

The project features a **Terminal Console Agent** with a structured Quality Auditor validation loop and an **Interactive 3D Web Dashboard** with real-time orbit playbacks and click-and-drag 3D camera controls.

---

## 🌟 Interactive 3D Operations Dashboard (FastAPI Web App)
We built a state-of-the-art browser interface serving live telemetry on **Port 8200**:
*   **3D HTML5 Canvas Orbit Viewer**: Click and drag to rotate the Earth sphere and watch all 54 LEO spacecraft orbit in 3D ECI coordinates.
*   **Dynamic Shortest-Path Overlay**: Visually overlays the active shortest-path route with thick, glowing neon lines and radar rings pulsing at ground stations.
*   **Simulation Time Control**: An interactive scrubber/slider ($t = 0$s to $1000$s) with an **Auto-Play** toggle, allowing you to watch the network graph and optimal path dynamically adapt as links break and form in real-time.
*   **Analytics Panels**: Elegant glassmorphic metrics cards showing latency gauges, path hop breakdowns, and Doppler tables with color-coded positive/negative frequency shifts.

---

## 🛠️ Codebase Architecture

```text
├── satellite_mcp.py        # FastMCP Server: Handles orbit math, line segment vector clamps, Dijkstra, and Doppler
├── satellite_agent.py      # CLI Agent: Native Session 5 executor loop, verifier, and 3D oblique Earth ASCII visualizer
├── satellite_web.py        # Web App: Serves the FastAPI server & the interactive 3D HTML5 operations dashboard
├── satellite_readme.md     # Student prompt qualification documentation and coordinate logs
└── README.md               # Main repository documentation & guide (This file)
```

---

## ⚙️ Mathematical & Physical Modeling

The constellation operates under rigorous physics calculations performed server-side by our MCP tools:

### 1. High-Fidelity Orbital Elements ($t$)
The 54 spacecraft are arranged in a $3 \times 18$ mesh with an inclination of $53.0^\circ$ and altitude of $550$ km ($R_{orbit} = 6921$ km). Mean motion (orbital angular velocity) is calculated using Earth's standard gravitational parameter:
$$\omega = \sqrt{\frac{GM_{Earth}}{R_{orbit}^3}}$$
Terrestrial stations are mapped into ECI coordinates under Earth rotation ($\Omega_{Earth} = 7.292115 \times 10^{-5}$ rad/s).

### 2. 3D Line-of-Sight Segment Clamping
To prevent communication signals from passing through the Earth bulk solid sphere, a 3D line-of-sight check is calculated. We find the closest point $P_{closest}$ along the transmitter-receiver segment to the Earth's center $(0,0,0)$ by projecting vectors:
$$u = -\frac{\vec{p}_1 \cdot \vec{v}}{\|\vec{v}\|^2}$$
If $0 < u < 1$, the closest point lies strictly inside the segment, and we ensure:
$$\|P_{closest}\| \ge R_{Earth} + 20\text{ km atmospheric buffer}$$

### 3. Dijkstra Shortest-Latency Routing
Graph meshes are built dynamically under strict connection range thresholds:
*   **Ground-to-Space**: $\le 2000$ km
*   **Space-to-Space**: $\le 2500$ km
Adjacency lists are constructed in a single call, and Dijkstra's algorithm solves the path of absolute minimum propagation latency (via speed of light $c \approx 299,792.458$ km/s).

### 4. Range Rate Doppler Shifts (10.0 GHz Links)
Instantaneous Doppler frequency shifts are computed by projecting the relative velocity vector of the spacecraft along the unit line-of-sight vector:
$$\Delta f = -f_0 \frac{\vec{v}_{relative} \cdot \vec{r}_{unit}}{c}$$
Where $f_0 = 10.0$ GHz ($1.0 \times 10^{10}$ Hz) and $\vec{v}_{relative} = \vec{v}_2 - \vec{v}_1$.

---

## 🚀 Qualified Prompt Engineering Standards

Our agent loop enforces strict prompt qualification standards designed for robust and reliable multi-turn tool workflows:

1.  **Explicit Reasoning**: The system prompt commands the model to strictly decouple math analysis from execution: *"never attempt to solve vector geometry, line-of-sight checks, or shortest path routing mentally."*
2.  **Structured Output Integration**: The auditor uses a strict Pydantic model (`RoutingVerdict`) via LLM Gateway V2 to confirm coordinates, link distances, path integrity, and formatting tolerances.
3.  **Separation of Reasoning & Tools**: The LLM agent functions as a high-level scheduler, while precise physics coordinates and Dijkstra meshes are calculated by the FastMCP tool registry.
4.  **Optimized Loop Throughput**: Rather than serial tool calls that exhaust LLM turn budgets, tools are refactored to take lightweight time parameters `t=100.0` and handle data loading server-side.

---

## 🏃 How to Run Locally

### 1. Launch the 3D Web Dashboard (Port 8200)
To experience the gorgeous click-and-drag 3D orbit viewer, auto-play simulation scrubber, and live pathing overlays:
```bash
uv run --with fastapi --with uvicorn --with mcp satellite_web.py
```
👉 Open your browser to: **[http://localhost:8200/](http://localhost:8200/)**

### 2. Run the Console Telemetry Agent Solver
To run the full executor solver loop, trigger the Pydantic Quality Auditor, and print the oblique 3D Earth wireframe console graphic:
```bash
uv run --with mcp --with pydantic satellite_agent.py
```

---

## 📊 Verified Console Telemetry Log Output

Below is the verified solver summary and oblique 3D wireframe console output generated at simulation time $t = 100.0$s:

```text
══════════════════════════════════════════════════════════════════════════════
🚀 Launching Multi-Step LEO Satellite Constellation Routing Agent V5
══════════════════════════════════════════════════════════════════════════════

📡 [Turn 1] Querying Constellation Operations Center...
   ↳ Provider : gemini (gemini-3.1-flash-lite-preview) | Latency: 1720 ms
   ↳ Dispatching 1 tool call(s) in parallel...
     ✅ get_node_positions({"t": 100}) ➜ {"London": {"pos": [3965.346, ...

📡 [Turn 2] Querying Constellation Operations Center...
   ↳ Provider : gemini (gemini-3.1-flash-lite-preview) | Latency: 1459 ms
   ↳ Dispatching 1 tool call(s) in parallel...
     ✅ find_shortest_path({"max_gs_range": 2000, "source": "London", "target": "New York", "max_ss_range": 2500, "t": 100}) ➜ {"path": ["London", "S42", "S41", "S40", "New York"], "total_latency_ms": 21.9139}

📡 [Turn 3] Querying Constellation Operations Center...
   ↳ Provider : gemini (gemini-3.1-flash-lite-preview) | Latency: 2023 ms
   ↳ Dispatching 1 tool call(s) in parallel...
     ✅ calculate_doppler_shift({"freq_hz": 10000000000, "vel1": [-0.001464, 0.289158, 0], "pos1": [3965.346, -20.0711, 4986.5088]...}) ➜ 81574.82

...

──────────────────────────────────────────────────────────────────────────────
📜 CONSTELLATION ROUTING OPERATIONS SUMMARY:
──────────────────────────────────────────────────────────────────────────────
The routing operation from London to New York at t = 100.0s has been completed. The optimal path utilizes three satellite hops.

### Routing Summary
*   **Path:** London → S42 → S41 → S40 → New York
*   **Total Propagation Latency:** 21.9139 ms
*   **Hop Count:** 4 hops (3 space-to-space, 2 ground-to-space)

### Doppler Shift Metrics (10.0 GHz Link)
| Hop | Link | Doppler Shift (Hz) |
| :--- | :--- | :--- |
| 1 | London → S42 | 81,574.82 |
| 2 | S42 → S41 | -0.01 |
| 3 | S41 → S40 | 0.00 |
| 4 | S40 → New York | -192,414.64 |
──────────────────────────────────────────────────────────────────────────────

🔍 Starting Structured Routing Verification...

📊 VERIFIED NETWORK ROUTING VERDICT:
   - Passed Verification: True
   - Reasoning          : The routing path is valid, and the latency and Doppler shift metrics are within expected operational tolerances for the specified time.
   - Source Station     : London
   - Destination Station: New York
   - Optimal Route Path : London ➜ S42 ➜ S41 ➜ S40 ➜ New York
   - Total Path Latency : 21.9139 ms
   - Wireless Link Hops : 4 hops
   - Max Doppler Shift  : 192414.64 Hz

══════════════════════════════════════════════════════════════════════════════
🛰️  LEO SATELLITE NETWORK ROUTING TELEMETRY GRAPH
══════════════════════════════════════════════════════════════════════════════
                                                                   
                                                                   
                    🛰️ 🛰️     🛰️  🛰️                +🛰️S41🛰️S42            
              🛰️🛰️                    🛰️   🛰️    +🛰️S40⚓Lon              
           🛰️                            🛰️   🗼New 🛰️                 
         🛰️🛰️                       🛰️        🛰️     🛰️      🛰️          
      🛰️                                     🛰️     🛰️                
            🛰️               🛰️                               🛰️      
       🛰️····· ·· · · · · · · · ·  · · ·🛰️· · · · · · ·· 🛰️····       
                 🛰️     🛰️                                     🛰️     
           🛰️      🛰️     🛰️        🛰️                       🛰️🛰️        
                  🛰️        🛰️                            🛰️          
                🛰️    🛰️     🛰️   🛰️                    🛰️🛰️             
                🛰️ 🛰️                 🛰️  🛰️     🛰️ 🛰️                   
                                                                   
                                                                   
══════════════════════════════════════════════════════════════════════════════
  Legend: ⚓ London (Source) | 🗼 New York (Dest) | 🛰️ Satellites | + Active Routing Hops
══════════════════════════════════════════════════════════════════════════════
```

---

## 🎥 Presentation Walkthrough
A complete video overview demonstrating the ECI physics equations, dynamic Dijkstra re-routing under time scrubbing, and the interactive web visualizer is available at:
*   **Submission Video Link**: [https://youtu.be/dummy-satellite-constellation-routing](https://youtu.be/dummy-satellite-constellation-routing) *(Placeholder for submission)*
