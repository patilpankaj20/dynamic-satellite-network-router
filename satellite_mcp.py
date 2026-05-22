"""
Satellite Constellation Network Router MCP Server.

Exposes high-fidelity trigonometry and graph theory tools to model orbital
spacecraft positions, check Earth line-of-sight blockage, calculate link delays,
perform Dijkstra path routing, and compute Doppler frequency shifts.
"""

import math
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("satellite-router-server")

# Global physical constants
EARTH_RADIUS = 6371.0  # km
GM_EARTH = 398600.44  # km^3/s^2
ROTATION_EARTH = 7.292115e-5  # rad/s (Earth angular speed)
SPEED_OF_LIGHT = 299792.458  # km/s

# Satellite constellation parameters
ALTITUDE = 550.0  # km
SAT_RADIUS = EARTH_RADIUS + ALTITUDE  # 6921.0 km
INCLINATION = math.radians(53.0)  # 53 degrees in radians

# Compute orbital angular velocity (mean motion)
# w = sqrt(GM / r^3)
OMEGA_S = math.sqrt(GM_EARTH / (SAT_RADIUS ** 3))

# Terrestrial Ground Stations
STATIONS = {
    "London": {"lat": 51.5074, "lon": -0.1278},
    "New York": {"lat": 40.7128, "lon": -74.0060}
}


@mcp.tool()
def get_node_positions(t: float) -> dict:
    """Calculate the 3D ECI coordinates (km) and velocity vectors (km/s) of all nodes at time t.
    
    Includes Ground Station A (London), Ground Station B (New York), and 54 LEO Satellites (S1..S54) 
    in 3 planes (18 satellites per plane).
    Returns a dictionary of nodes with position [x, y, z] and velocity [vx, vy, vz].
    """
    nodes = {}
    
    # 1. Calculate ground stations positions under Earth rotation
    for name, coords in STATIONS.items():
        lat_rad = math.radians(coords["lat"])
        lon_0_rad = math.radians(coords["lon"])
        
        # Current longitude after rotating for t seconds
        lon_t_rad = lon_0_rad + ROTATION_EARTH * t
        
        x = EARTH_RADIUS * math.cos(lat_rad) * math.cos(lon_t_rad)
        y = EARTH_RADIUS * math.cos(lat_rad) * math.sin(lon_t_rad)
        z = EARTH_RADIUS * math.sin(lat_rad)
        
        # Velocity in ECI frame (w x r)
        vx = -ROTATION_EARTH * y
        vy = ROTATION_EARTH * x
        vz = 0.0
        
        nodes[name] = {
            "pos": [round(x, 4), round(y, 4), round(z, 4)],
            "vel": [round(vx, 6), round(vy, 6), round(vz, 6)],
            "type": "ground"
        }
        
    # 2. Calculate 54 LEO Satellites in 3 orbital planes (18 satellites per plane)
    # Plane 1: RAAN = 0 (S1..S18)
    # Plane 2: RAAN = 120 deg (2*pi/3) (S19..S36)
    # Plane 3: RAAN = 240 deg (4*pi/3) (S37..S54)
    num_planes = 3
    sats_per_plane = 18
    for plane in range(num_planes):
        raan = plane * (2.0 * math.pi / num_planes)
        for sat in range(1, sats_per_plane + 1):
            sat_id = plane * sats_per_plane + sat
            name = f"S{sat_id}"
            
            # True anomaly u
            u = OMEGA_S * t + (sat - 1) * (2.0 * math.pi / sats_per_plane)
            
            # Position in ECI frame
            x_orb = SAT_RADIUS * math.cos(u)
            y_orb = SAT_RADIUS * math.sin(u)
            
            # Rotate by inclination and RAAN
            x = x_orb * math.cos(raan) - y_orb * math.cos(INCLINATION) * math.sin(raan)
            y = x_orb * math.sin(raan) + y_orb * math.cos(INCLINATION) * math.cos(raan)
            z = y_orb * math.sin(INCLINATION)
            
            # Velocity in ECI frame
            vx_orb = -SAT_RADIUS * OMEGA_S * math.sin(u)
            vy_orb = SAT_RADIUS * OMEGA_S * math.cos(u)
            
            vx = vx_orb * math.cos(raan) - vy_orb * math.cos(INCLINATION) * math.sin(raan)
            vy = vx_orb * math.sin(raan) + vy_orb * math.cos(INCLINATION) * math.cos(raan)
            vz = vy_orb * math.sin(INCLINATION)
            
            nodes[name] = {
                "pos": [round(x, 4), round(y, 4), round(z, 4)],
                "vel": [round(vx, 6), round(vy, 6), round(vz, 6)],
                "type": "satellite"
            }
            
    return nodes


@mcp.tool()
def check_line_of_sight(pos1: list[float], pos2: list[float]) -> bool:
    """Determine if a 3D line-of-sight path between two nodes is blocked by the Earth (radius 6371 km).
    
    Uses 3D vector algebra to check the distance from Earth's center (0,0,0) to the line segment.
    """
    p1 = pos1
    p2 = pos2
    
    # Vector from p1 to p2
    v = [p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]]
    v_len_sq = v[0]**2 + v[1]**2 + v[2]**2
    if v_len_sq < 1e-9:
        return True  # Nodes are at the same point
        
    # Project origin onto the infinite line p1 -> p2
    # u = -p1 . v / ||v||^2
    dot = p1[0]*v[0] + p1[1]*v[1] + p1[2]*v[2]
    u = -dot / v_len_sq
    
    if 0.0 < u < 1.0:
        # Closest point on the infinite line lies strictly inside the segment p1 -> p2
        closest = [
            p1[0] + u * v[0],
            p1[1] + u * v[1],
            p1[2] + u * v[2]
        ]
        dist_sq = closest[0]**2 + closest[1]**2 + closest[2]**2
        dist = math.sqrt(dist_sq)
        # Line of sight exists if the path stays at least 6391 km away from center (20 km atmospheric safety buffer)
        return dist >= (EARTH_RADIUS + 20.0)
    else:
        # Closest point on infinite line is outside the segment.
        # The segment is closest to the origin at one of its endpoints.
        # Check that neither endpoint is physically inside the Earth.
        r1_sq = p1[0]**2 + p1[1]**2 + p1[2]**2
        r2_sq = p2[0]**2 + p2[1]**2 + p2[2]**2
        return r1_sq >= EARTH_RADIUS**2 and r2_sq >= EARTH_RADIUS**2



@mcp.tool()
def calculate_link_metrics(pos1: list[float], pos2: list[float], max_range: float) -> dict:
    """Calculate Euclidean distance (km) and propagation latency (ms) between two 3D positions.
    
    Returns: {"distance_km": dist, "latency_ms": latency, "in_range": in_range}
    Ground-to-Space link limit: ~2000 km, Space-to-Space link limit: ~2500 km.
    """
    dx = pos2[0] - pos1[0]
    dy = pos2[1] - pos1[1]
    dz = pos2[2] - pos1[2]
    dist = math.sqrt(dx*dx + dy*dy + dz*dz)
    
    # Propagation latency = distance / speed of light (299,792.458 km/s) * 1000 ms/s
    latency = (dist / SPEED_OF_LIGHT) * 1000.0
    
    return {
        "distance_km": round(dist, 4),
        "latency_ms": round(latency, 4),
        "in_range": dist <= max_range
    }


@mcp.tool()
def get_active_graph(t: float, max_gs_range: float, max_ss_range: float) -> dict:
    """Construct the active network connection graph of all nodes at time t.
    
    Checks distance limits (max_gs_range for ground-to-space/space-to-ground, max_ss_range for space-to-space)
    and Earth line-of-sight blockage for all possible node pairs.
    Returns a dictionary of adjacency lists: {node: {neighbor: latency_ms}}
    """
    nodes = get_node_positions(t)
    graph = {node: {} for node in nodes}
    node_names = list(nodes.keys())
    n = len(node_names)
    
    # Check all pairs
    for i in range(n):
        for j in range(i + 1, n):
            name1 = node_names[i]
            name2 = node_names[j]
            n1 = nodes[name1]
            n2 = nodes[name2]
            
            # Direct ground-to-ground links are not permitted physically
            if n1["type"] == "ground" and n2["type"] == "ground":
                continue
                
            limit = max_gs_range if (n1["type"] == "ground" or n2["type"] == "ground") else max_ss_range
            
            # 1. Distance check
            p1 = n1["pos"]
            p2 = n2["pos"]
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            dz = p2[2] - p1[2]
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            if dist > limit:
                continue
                
            # 2. Line of sight check
            if not check_line_of_sight(p1, p2):
                continue
                
            # 3. Calculate latency (speed of light propagation)
            latency = (dist / SPEED_OF_LIGHT) * 1000.0
            
            # Add to graph (bidirectional link)
            graph[name1][name2] = round(latency, 4)
            graph[name2][name1] = round(latency, 4)
            
    return graph


@mcp.tool()
def find_shortest_path(t: float, source: str, target: str, max_gs_range: float, max_ss_range: float) -> dict:
    """Find the shortest latency routing path between source and target at time t using Dijkstra's algorithm.
    
    Returns: {"path": [node1, node2...], "total_latency_ms": total}
    Raises ValueError if no valid route is found.
    """
    graph = get_active_graph(t, max_gs_range, max_ss_range)
    # Dijkstra's Algorithm
    distances = {node: float('inf') for node in graph}
    distances[source] = 0.0
    previous = {node: None for node in graph}
    unvisited = set(graph.keys())
    
    while unvisited:
        # Find unvisited node with minimum distance
        current = min(unvisited, key=lambda node: distances[node])
        
        if distances[current] == float('inf'):
            break
            
        if current == target:
            break
            
        unvisited.remove(current)
        
        for neighbor, weight in graph[current].items():
            if neighbor not in distances:
                continue
            alt = distances[current] + weight
            if alt < distances[neighbor]:
                distances[neighbor] = alt
                previous[neighbor] = current
                
    # Reconstruct path
    path = []
    curr = target
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()
    
    if len(path) == 1 and path[0] == target and source != target:
        raise ValueError(f"No valid line-of-sight routing path exists between '{source}' and '{target}'.")
        
    return {
        "path": path,
        "total_latency_ms": round(distances[target], 4)
    }


@mcp.tool()
def calculate_doppler_shift(
    pos1: list[float], vel1: list[float],
    pos2: list[float], vel2: list[float],
    freq_hz: float
) -> float:
    """Calculate the instantaneous Doppler frequency shift (Hz) on a transmitter-receiver link.
    
    Formula: delta_f = -f0 * (v_relative . r_relative_unit) / c
    """
    # Position vector from 1 to 2
    r = [pos2[0] - pos1[0], pos2[1] - pos1[1], pos2[2] - pos1[2]]
    dist = math.sqrt(r[0]**2 + r[1]**2 + r[2]**2)
    if dist < 1e-9:
        return 0.0
        
    r_unit = [r[0] / dist, r[1] / dist, r[2] / dist]
    
    # Relative velocity vector (v2 - v1)
    v_rel = [vel2[0] - vel1[0], vel2[1] - vel1[1], vel2[2] - vel1[2]]
    
    # Projection of relative velocity along line of sight (range rate)
    v_los = v_rel[0]*r_unit[0] + v_rel[1]*r_unit[1] + v_rel[2]*r_unit[2]
    
    # Doppler shift
    doppler = -freq_hz * (v_los / SPEED_OF_LIGHT)
    return round(doppler, 2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
