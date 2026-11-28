import os
import random
from pathlib import Path

def generate_aerial_crowd_bg():
    random.seed(42)
    crowd_dots = []

    # Corridor 1: Main Entrance (dense flow)
    for _ in range(350):
        x = random.gauss(400, 75)
        y = random.gauss(540, 180)
        r = random.uniform(2.0, 3.8)
        opacity = random.uniform(0.35, 0.75)
        fill = random.choice(['#1e293b', '#334155', '#475569', '#0f172a', '#1e3a8a', '#064e3b'])
        crowd_dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>')

    # Corridor 2: Central Plaza (high density clusters)
    for _ in range(600):
        x = random.gauss(960, 160)
        y = random.gauss(500, 140)
        r = random.uniform(1.8, 3.5)
        opacity = random.uniform(0.40, 0.80)
        fill = random.choice(['#0f172a', '#1e293b', '#334155', '#475569', '#3b0764', '#14532d'])
        crowd_dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>')

    # Corridor 3: North Promenade (moving stream)
    for _ in range(400):
        x = random.gauss(1450, 110)
        y = random.gauss(420, 160)
        r = random.uniform(2.0, 3.6)
        opacity = random.uniform(0.35, 0.70)
        fill = random.choice(['#1e293b', '#0f172a', '#334155', '#1e3a8a'])
        crowd_dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>')

    # Scattered perimeter patrons
    for _ in range(250):
        x = random.uniform(100, 1820)
        y = random.uniform(100, 980)
        r = random.uniform(1.5, 3.0)
        opacity = random.uniform(0.25, 0.55)
        fill = random.choice(['#334155', '#475569', '#64748b'])
        crowd_dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>')

    dots_str = "\n    ".join(crowd_dots)

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <defs>
    <linearGradient id="ground-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="30%" stop-color="#cbd5e1"/>
      <stop offset="70%" stop-color="#dbeafe"/>
      <stop offset="100%" stop-color="#e2e8f0"/>
    </linearGradient>
    <pattern id="aerial-grid" width="120" height="120" patternUnits="userSpaceOnUse">
      <path d="M 120 0 L 0 0 0 120" fill="none" stroke="#94a3b8" stroke-width="0.75" stroke-opacity="0.35" stroke-dasharray="3,3"/>
    </pattern>
    <pattern id="paving" width="30" height="30" patternUnits="userSpaceOnUse">
      <rect width="28" height="28" fill="#f1f5f9" fill-opacity="0.6"/>
      <path d="M 0 0 L 30 0 30 30 0 30 Z" fill="none" stroke="#cbd5e1" stroke-width="0.5" stroke-opacity="0.4"/>
    </pattern>
  </defs>

  <!-- Base Terrain / Venue Ground -->
  <rect width="1920" height="1080" fill="url(#ground-grad)"/>
  <rect width="1920" height="1080" fill="url(#aerial-grid)"/>

  <!-- Landscaped Perimeter / Green Areas -->
  <path d="M 0,0 L 500,0 C 450,180 320,280 200,320 C 80,360 0,380 0,380 Z" fill="#86efac" fill-opacity="0.35"/>
  <path d="M 1400,0 C 1480,120 1620,180 1920,200 L 1920,0 Z" fill="#86efac" fill-opacity="0.35"/>
  <path d="M 0,800 C 150,820 280,920 350,1080 L 0,1080 Z" fill="#86efac" fill-opacity="0.35"/>
  <path d="M 1550,1080 C 1600,940 1720,860 1920,840 L 1920,1080 Z" fill="#86efac" fill-opacity="0.35"/>

  <!-- Paved Concourse & Plaza Surfaces -->
  <path d="M 260,180 L 750,140 L 1250,180 L 1680,260 L 1750,780 L 1280,880 L 680,860 L 220,740 Z" fill="url(#paving)" stroke="#94a3b8" stroke-width="1.5" stroke-opacity="0.5"/>

  <!-- Main Plaza Central Circle -->
  <ellipse cx="960" cy="520" rx="280" ry="220" fill="#ffffff" fill-opacity="0.55" stroke="#059669" stroke-width="2" stroke-dasharray="8,6" stroke-opacity="0.6"/>
  <ellipse cx="960" cy="520" rx="160" ry="120" fill="#f8fafc" fill-opacity="0.7" stroke="#0284c7" stroke-width="1.5" stroke-opacity="0.5"/>

  <!-- Safety Corridors / Access Paths -->
  <path d="M 100,540 L 680,540" stroke="#059669" stroke-width="32" stroke-opacity="0.18" stroke-linecap="round"/>
  <path d="M 1240,520 L 1820,480" stroke="#0284c7" stroke-width="32" stroke-opacity="0.18" stroke-linecap="round"/>
  <path d="M 960,200 L 960,360" stroke="#d97706" stroke-width="28" stroke-opacity="0.18" stroke-linecap="round"/>
  <path d="M 960,680 L 960,940" stroke="#059669" stroke-width="28" stroke-opacity="0.18" stroke-linecap="round"/>

  <!-- Calibrated Safety Zones (Tactile Aerial Demarcations) -->
  <rect x="300" y="380" width="340" height="320" rx="12" fill="rgba(16,185,129,0.06)" stroke="#10b981" stroke-width="1.8" stroke-dasharray="6,4" stroke-opacity="0.7"/>
  <text x="315" y="410" font-family="monospace" font-size="13" font-weight="bold" fill="#047857" letter-spacing="1">[ZONE A - WEST GATE ENTRANCE]</text>

  <rect x="760" y="340" width="400" height="360" rx="12" fill="rgba(2,132,199,0.06)" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="6,4" stroke-opacity="0.7"/>
  <text x="775" y="370" font-family="monospace" font-size="13" font-weight="bold" fill="#0369a1" letter-spacing="1">[ZONE B - MAIN CENTRAL PLAZA]</text>

  <rect x="1260" y="320" width="380" height="300" rx="12" fill="rgba(245,158,11,0.06)" stroke="#f59e0b" stroke-width="1.8" stroke-dasharray="6,4" stroke-opacity="0.7"/>
  <text x="1275" y="350" font-family="monospace" font-size="13" font-weight="bold" fill="#b45309" letter-spacing="1">[ZONE C - CONCOURSE CORRIDOR]</text>

  <!-- Aerial Drone Surveillance Reticle & HUD Markings -->
  <circle cx="960" cy="520" r="420" fill="none" stroke="#059669" stroke-width="1" stroke-opacity="0.3" stroke-dasharray="12,8"/>
  <line x1="960" y1="80" x2="960" y2="160" stroke="#059669" stroke-width="1.5" stroke-opacity="0.6"/>
  <line x1="960" y1="880" x2="960" y2="960" stroke="#059669" stroke-width="1.5" stroke-opacity="0.6"/>
  <line x1="500" y1="520" x2="580" y2="520" stroke="#059669" stroke-width="1.5" stroke-opacity="0.6"/>
  <line x1="1340" y1="520" x2="1420" y2="520" stroke="#059669" stroke-width="1.5" stroke-opacity="0.6"/>
  
  <text x="50" y="70" font-family="monospace" font-size="14" font-weight="bold" fill="#334155" letter-spacing="1.5">SENTINEL UAV-01 // ALT: 45.2M // CAM: NADIR 84° FOV // GPS: 13.0827°N, 80.2707°E</text>
  <text x="50" y="95" font-family="monospace" font-size="12" font-weight="600" fill="#64748b" letter-spacing="1">OPTICAL FEED: 4K RES // REAL-TIME CALIBRATED SURVEILLANCE OVERLAY</text>

  <!-- Flow Direction Arrows -->
  <g stroke="#059669" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.55" fill="none">
    <path d="M 420 540 L 520 540 M 500 530 L 520 540 L 500 550"/>
    <path d="M 820 520 L 920 520 M 900 510 L 920 520 L 900 530"/>
    <path d="M 1020 520 L 1120 520 M 1100 510 L 1120 520 L 1100 530"/>
    <path d="M 1320 490 L 1420 490 M 1400 480 L 1420 490 L 1400 500"/>
  </g>

  <!-- Aerial Crowd Clusters (Rendered Pedestrians) -->
  <g id="crowd-layer">
    {dots_str}
  </g>

  <!-- Soft Vignette Edge Shading -->
  <rect width="1920" height="1080" fill="none" stroke="#64748b" stroke-width="24" stroke-opacity="0.15"/>
</svg>"""

    for target_dir in ["dashboard/assets", "sentinel/dashboard/assets"]:
        p = Path(target_dir)
        p.mkdir(parents=True, exist_ok=True)
        file_path = p / "aerial_crowd_bg.svg"
        file_path.write_text(svg_content, encoding="utf-8")
        print(f"Saved: {file_path} ({len(svg_content)} bytes)")

if __name__ == "__main__":
    generate_aerial_crowd_bg()
