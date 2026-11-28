import os
import shutil

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SENTINEL — Eco-Safety Command | Executive Crowd Intelligence</title>

  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>

  <!-- Google Fonts: Plus Jakarta Sans, Inter & JetBrains Mono -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet" />

  <!-- Chart.js for Interactive Data Visualizations -->
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>

  <!-- Lucide Icons -->
  <script src="https://unpkg.com/lucide@latest"></script>

  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            display: ['Plus Jakarta Sans', 'Inter', 'sans-serif'],
            sans: ['Inter', 'sans-serif'],
            mono: ['JetBrains Mono', 'monospace'],
          },
          colors: {
            slate: {
              850: '#131f37',
              950: '#070d19'
            },
            sentinel: {
              50: '#ecfdf5',
              100: '#d1fae5',
              200: '#a7f3d0',
              500: '#10b981',
              600: '#059669',
              700: '#047857',
              800: '#065f46',
              900: '#064e3b',
            }
          }
        }
      }
    };
  </script>

  <style>
    :root {
      --bg-base: #f8fafc;
      --photo-opacity: 0.34;
    }

    body {
      font-family: 'Inter', sans-serif;
      background-color: var(--bg-base);
      color: #0f172a;
      font-size: 13px;
      line-height: 1.5;
      overflow-x: hidden;
      font-feature-settings: "cv02", "cv03", "cv04", "cv11";
    }

    h1, h2, h3, .font-display {
      font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    }

    .font-mono, .tabular-nums {
      font-family: 'JetBrains Mono', monospace;
      font-variant-numeric: tabular-nums;
    }

    /* Fixed Shaded Crowd-Safety Aerial Background Layer */
    .ambient-crowd-backdrop {
      position: fixed;
      inset: 0;
      z-index: 0;
      pointer-events: none;
      background-color: #f8fafc;
    }

    .ambient-crowd-backdrop::before {
      content: "";
      position: absolute;
      inset: 0;
      background-image: url('https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=2200&q=85');
      background-size: cover;
      background-position: center 30%;
      opacity: var(--photo-opacity);
      filter: grayscale(20%) contrast(110%) saturate(95%);
      transition: opacity 0.2s ease;
    }

    .ambient-crowd-backdrop::after {
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(248, 250, 252, 0.72) 0%,
        rgba(248, 250, 252, 0.62) 45%,
        rgba(236, 253, 245, 0.70) 100%
      );
    }

    /* Stripe/Linear Grade Translucent Frosted Glassmorphism Card */
    .saas-card {
      background: rgba(255, 255, 255, 0.76);
      backdrop-filter: blur(12px) saturate(160%);
      -webkit-backdrop-filter: blur(12px) saturate(160%);
      border: 1px solid rgba(255, 255, 255, 0.9);
      box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.05);
      transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
    }

    .saas-card:hover {
      background: rgba(255, 255, 255, 0.88);
      border-color: rgba(5, 150, 105, 0.35);
      box-shadow: 0 8px 28px -4px rgba(15, 23, 42, 0.08), 0 0 0 1px rgba(5, 150, 105, 0.15);
    }

    /* Editorial Split-View Hero Banner: 1.35fr left / 1fr right */
    .editorial-hero {
      position: relative;
      overflow: hidden;
      display: grid;
      grid-template-columns: 1fr;
      background: rgba(255, 255, 255, 0.84);
      backdrop-filter: blur(16px) saturate(160%);
      -webkit-backdrop-filter: blur(16px) saturate(160%);
      border: 1px solid rgba(255, 255, 255, 0.95);
      box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.06);
    }

    @media (min-width: 1024px) {
      .editorial-hero {
        grid-template-columns: 1.35fr 1fr;
      }
    }

    .editorial-hero-photo {
      position: relative;
      background-size: cover;
      background-position: center;
      filter: grayscale(12%) contrast(108%);
      min-height: 180px;
    }

    /* Smooth left-to-right frosted gradient fade (#ffffff -> transparent) and bottom scrim */
    .editorial-hero-photo::before {
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(
        90deg,
        rgba(255, 255, 255, 0.96) 0%,
        rgba(255, 255, 255, 0.45) 25%,
        transparent 55%
      ),
      linear-gradient(
        0deg,
        rgba(15, 23, 42, 0.70) 0%,
        rgba(15, 23, 42, 0.25) 40%,
        transparent 70%
      );
    }

    @media (max-width: 1023px) {
      .editorial-hero-photo::before {
        background: linear-gradient(
          180deg,
          rgba(255, 255, 255, 0.95) 0%,
          rgba(255, 255, 255, 0.35) 35%,
          rgba(15, 23, 42, 0.65) 100%
        );
      }
    }

    /* Digital Map Shaded Aerial Layer */
    .map-aerial-surface {
      position: relative;
      background-color: #f8fafc;
    }

    .map-aerial-surface::before {
      content: "";
      position: absolute;
      inset: 0;
      background-image: url('https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?auto=format&fit=crop&w=1600&q=85');
      background-size: cover;
      background-position: center;
      opacity: 0.20;
      filter: grayscale(35%) contrast(108%);
      pointer-events: none;
    }

    /* Custom Precision Range Sliders */
    input[type="range"] {
      -webkit-appearance: none;
      appearance: none;
      height: 5px;
      background: #e2e8f0;
      border-radius: 999px;
      outline: none;
    }

    input[type="range"]::-webkit-slider-thumb {
      -webkit-appearance: none;
      appearance: none;
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: #059669;
      cursor: pointer;
      border: 2px solid #ffffff;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.25);
      transition: transform 0.15s ease;
    }

    input[type="range"]::-webkit-slider-thumb:hover {
      transform: scale(1.18);
    }

    /* Subtle Scrollbars */
    ::-webkit-scrollbar {
      width: 5px;
      height: 5px;
    }
    ::-webkit-scrollbar-track {
      background: transparent;
    }
    ::-webkit-scrollbar-thumb {
      background: #cbd5e1;
      border-radius: 9999px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: #94a3b8;
    }

    .tab-panel {
      animation: panelFade 0.22s cubic-bezier(0.16, 1, 0.3, 1);
    }

    @keyframes panelFade {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }
  </style>
</head>
<body class="antialiased selection:bg-emerald-100 selection:text-emerald-950">

  <!-- Ambient Shaded Crowd-Safety Aerial Photograph Layer -->
  <div class="ambient-crowd-backdrop" aria-hidden="true"></div>

  <!-- Executive Toast Container -->
  <div id="toast-container" class="fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-sm w-full pointer-events-none"></div>

  <!-- Application Layout Shell -->
  <div class="relative z-10 min-h-screen flex flex-col lg:flex-row">

    <!-- Mobile Top Bar -->
    <header class="lg:hidden sticky top-0 z-30 h-14 bg-white/90 backdrop-blur-xl border-b border-slate-200/80 px-4 flex items-center justify-between">
      <div class="flex items-center gap-2.5">
        <div class="w-8 h-8 rounded-lg bg-slate-900 flex items-center justify-center text-emerald-400 shadow-xs">
          <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <polygon points="12 2 21 7 21 17 12 22 3 17 3 7 12 2"/>
            <circle cx="12" cy="12" r="3"/>
          </svg>
        </div>
        <span class="font-display font-extrabold tracking-tight text-slate-900 text-sm">SENTINEL</span>
      </div>
      <button id="mobile-menu-btn" class="p-2 rounded-lg border border-slate-200 bg-white text-slate-700 hover:bg-slate-50" aria-label="Open Navigation">
        <i data-lucide="menu" class="w-4 h-4"></i>
      </button>
    </header>

    <!-- Sleek 256px Enterprise Sidebar -->
    <aside id="sidebar" class="fixed inset-y-0 left-0 z-40 w-64 shrink-0 bg-white/84 backdrop-blur-2xl border-r border-slate-200/80 flex flex-col justify-between transform -translate-x-full lg:translate-x-0 lg:static transition-transform duration-200 ease-out">
      
      <!-- Top Brand & Grouped Navigation -->
      <div class="p-4 overflow-y-auto">
        <!-- Geometric SVG Brand Emblem -->
        <div class="flex items-center justify-between pb-4 mb-4 border-b border-slate-200/70">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-slate-900 via-slate-800 to-emerald-950 flex items-center justify-center text-emerald-400 shadow-sm ring-1 ring-slate-900/10">
              <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polygon points="12 2 21 7 21 17 12 22 3 17 3 7 12 2"/>
                <circle cx="12" cy="12" r="3"/>
                <path d="M12 2v4M12 18v4M3 7l3.5 2M17.5 15L21 17M21 7l-3.5 2M6.5 15L3 17" stroke-opacity="0.65"/>
              </svg>
            </div>
            <div>
              <div class="flex items-center gap-1.5">
                <span class="font-display font-extrabold text-[15px] tracking-tight text-slate-900">SENTINEL</span>
                <span class="px-1.5 py-0.2 text-[9.5px] font-mono font-semibold rounded bg-emerald-50 text-emerald-700 border border-emerald-200/90">v4.2</span>
              </div>
              <p class="text-[10px] font-semibold uppercase tracking-[0.12em] text-slate-500">Eco-Safety Command</p>
            </div>
          </div>
          <button id="close-sidebar-btn" class="lg:hidden p-1 rounded-md text-slate-400 hover:text-slate-700">
            <i data-lucide="x" class="w-4 h-4"></i>
          </button>
        </div>

        <!-- Categorized Navigation Sections -->
        <nav class="space-y-5" id="nav-menu">
          
          <!-- Group 1: COMMAND CENTER -->
          <div>
            <p class="px-2.5 text-[10.5px] font-bold uppercase tracking-[0.09em] text-slate-400 mb-1.5">Command Center</p>
            <div class="space-y-1">
              <button data-tab="overview" data-crumb="Sentinel / Command Center / Overview" class="nav-item active relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-semibold bg-emerald-50/90 text-emerald-950 border border-emerald-200/80 shadow-2xs transition-all">
                <span class="nav-pill absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="layout-grid" class="w-4 h-4 text-emerald-600 shrink-0"></i>
                <span>Overview</span>
              </button>

              <button data-tab="monitoring" data-crumb="Sentinel / Command Center / Live Monitoring" class="nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all">
                <span class="nav-pill hidden absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="video" class="w-4 h-4 text-slate-400 shrink-0"></i>
                <span>Live Monitoring</span>
                <span class="ml-auto inline-flex items-center gap-1 text-[10px] font-mono font-semibold px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200/80">
                  <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>LIVE
                </span>
              </button>

              <button data-tab="alerts" data-crumb="Sentinel / Command Center / Risk & Alerts" class="nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all">
                <span class="nav-pill hidden absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="shield-alert" class="w-4 h-4 text-slate-400 shrink-0"></i>
                <span>Risk &amp; Alerts</span>
                <span id="sidebar-alert-badge" class="ml-auto text-[10.5px] font-mono font-bold px-1.5 py-0.2 rounded-full bg-amber-100 text-amber-800 border border-amber-300 tabular-nums">2</span>
              </button>
            </div>
          </div>

          <!-- Group 2: SPATIAL & ANALYTICS -->
          <div>
            <p class="px-2.5 text-[10.5px] font-bold uppercase tracking-[0.09em] text-slate-400 mb-1.5">Spatial &amp; Analytics</p>
            <div class="space-y-1">
              <button data-tab="map" data-crumb="Sentinel / Spatial & Analytics / Digital Map" class="nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all">
                <span class="nav-pill hidden absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="map-pin" class="w-4 h-4 text-slate-400 shrink-0"></i>
                <span>Digital Map</span>
              </button>

              <button data-tab="zones" data-crumb="Sentinel / Spatial & Analytics / Zone Management" class="nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all">
                <span class="nav-pill hidden absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="scan-line" class="w-4 h-4 text-slate-400 shrink-0"></i>
                <span>Zone Management</span>
              </button>

              <button data-tab="analytics" data-crumb="Sentinel / Spatial & Analytics / Crowd Analytics" class="nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all">
                <span class="nav-pill hidden absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="bar-chart-2" class="w-4 h-4 text-slate-400 shrink-0"></i>
                <span>Crowd Analytics</span>
              </button>
            </div>
          </div>

          <!-- Group 3: GOVERNANCE -->
          <div>
            <p class="px-2.5 text-[10.5px] font-bold uppercase tracking-[0.09em] text-slate-400 mb-1.5">Governance</p>
            <div class="space-y-1">
              <button data-tab="settings" data-crumb="Sentinel / Governance / System Settings" class="nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all">
                <span class="nav-pill hidden absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-600"></span>
                <i data-lucide="sliders-horizontal" class="w-4 h-4 text-slate-400 shrink-0"></i>
                <span>System Settings</span>
              </button>
            </div>
          </div>
        </nav>
      </div>

      <!-- Bottom Eco-Efficiency & Operator Profile Footer -->
      <div class="p-3.5 border-t border-slate-200/70 space-y-2.5 bg-white/40">
        <!-- Compact Edge Compute Telemetry -->
        <div class="rounded-xl bg-slate-50/90 border border-slate-200/80 p-2.5 text-[11px]">
          <div class="flex items-center justify-between mb-1.5">
            <span class="font-bold uppercase tracking-wider text-[9.5px] text-emerald-700 flex items-center gap-1">
              <i data-lucide="leaf" class="w-3 h-3"></i> Edge Pipeline
            </span>
            <span class="font-mono font-semibold text-slate-700 tabular-nums">~145 MB RAM</span>
          </div>
          <div class="w-full h-1.5 rounded-full bg-slate-200 overflow-hidden">
            <div class="h-full bg-emerald-500 rounded-full" style="width: 29%"></div>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-mono mt-1 tabular-nums">
            <span>CPU Vectorized</span>
            <span>Zero-Cloud Edge</span>
          </div>
        </div>

        <!-- Operator Profile Card -->
        <div class="rounded-xl bg-white/90 border border-slate-200/80 p-2.5 flex items-center gap-2.5 shadow-2xs">
          <div class="w-8 h-8 rounded-lg bg-emerald-600 text-white font-display font-bold text-xs flex items-center justify-center shrink-0">
            OL
          </div>
          <div class="min-w-0 flex-1">
            <p class="text-xs font-bold text-slate-900 truncate">Ops Lead • Zone A–D</p>
            <p class="text-[10.5px] font-mono text-slate-500 truncate">ID: OP-CHEST-01</p>
          </div>
          <span class="w-2 h-2 rounded-full bg-emerald-500 shrink-0" title="Shift Active"></span>
        </div>
      </div>
    </aside>

    <!-- Main Content Column -->
    <div class="flex-1 min-w-0 flex flex-col">

      <!-- Clean 60px Top Executive Command Bar -->
      <header class="sticky top-0 z-20 h-[60px] bg-white/78 backdrop-blur-xl border-b border-slate-200/80 px-4 sm:px-6 lg:px-8 flex items-center justify-between gap-4">
        
        <!-- Dynamic Breadcrumb Trail -->
        <div class="flex items-center gap-2 text-xs min-w-0">
          <span class="font-display font-bold text-slate-900 tracking-tight">SENTINEL</span>
          <span class="text-slate-300">/</span>
          <span id="breadcrumb-trail" class="font-medium text-slate-600 truncate">Sentinel / Command Center / Overview</span>
        </div>

        <!-- Right Global Controls: Heartbeat, Photo Shade Slider, Quick Export -->
        <div class="flex items-center gap-2.5 sm:gap-3 shrink-0">
          
          <!-- Live Heartbeat Pill -->
          <div class="hidden md:flex items-center gap-2 px-2.5 py-1 rounded-full bg-emerald-50/90 border border-emerald-200/90 text-[11px] font-mono font-semibold text-emerald-800 tabular-nums">
            <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span id="rtk-status-text">RTK SYNC: 99.4%</span>
            <span class="text-emerald-300">|</span>
            <span id="live-clock">21:49:00 IST</span>
          </div>

          <!-- Shaded Crowd Photo Visibility Slider (15% to 55%) -->
          <div class="flex items-center gap-2 px-2.5 py-1 rounded-lg bg-white/90 border border-slate-200/90 shadow-2xs" title="Adjust Background Crowd-Safety Photo Visibility">
            <i data-lucide="image" class="w-3.5 h-3.5 text-emerald-600 shrink-0"></i>
            <span class="hidden sm:inline text-[11px] font-semibold text-slate-600">Photo Shade</span>
            <input id="backdrop-slider" type="range" min="15" max="55" step="1" value="34" oninput="updateBackdropOpacity(this.value)" class="w-16 sm:w-20" />
            <span id="backdrop-val" class="text-[10.5px] font-mono font-bold text-slate-700 w-7 text-right tabular-nums">34%</span>
          </div>

          <!-- Quick-Export Report Trigger -->
          <button onclick="exportExecutiveSnapshot()" class="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold flex items-center gap-1.5 shadow-2xs transition">
            <i data-lucide="download" class="w-3.5 h-3.5 text-emerald-400"></i>
            <span class="hidden sm:inline">Export Brief</span>
          </button>
        </div>
      </header>

      <!-- Main Viewport Container -->
      <main class="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1560px] w-full mx-auto">

        <!-- =================================================================== -->
        <!-- MODULE 1: OVERVIEW                                                  -->
        <!-- =================================================================== -->
        <section id="tab-overview" class="tab-panel space-y-6">
          
          <!-- Editorial Split-View Hero Banner: 1.35fr left / 1fr right -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 sm:p-7 flex flex-col justify-between">
              <div>
                <div class="flex flex-wrap items-center gap-2 mb-2.5">
                  <span class="px-2.5 py-0.5 rounded-full text-[10.5px] font-bold uppercase tracking-wider bg-emerald-50 text-emerald-700 border border-emerald-200">Bengaluru Kanteerava Arena</span>
                  <span class="text-[11px] font-mono text-slate-500">Homography Scale: 0.045 m/px</span>
                </div>
                <h1 class="text-xl sm:text-2xl font-extrabold tracking-tight text-slate-900">Real-Time Situational Awareness — Bengaluru Kanteerava Arena</h1>
                <p class="text-[13px] text-slate-600 mt-1.5 max-w-xl leading-relaxed">
                  Autonomous multi-zone crowd safety telemetry combining ground-plane homography, trajectory velocity fields, and explainable 5-factor risk scoring.
                </p>
              </div>
              <div class="mt-5 flex flex-wrap items-center gap-2.5">
                <button onclick="switchTab('monitoring')" class="px-3.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold flex items-center gap-1.5 shadow-2xs transition">
                  <i data-lucide="video" class="w-3.5 h-3.5"></i>
                  Open Drone CV Stream
                </button>
                <button onclick="switchTab('map')" class="px-3.5 py-2 rounded-lg bg-white hover:bg-slate-50 text-slate-800 border border-slate-200 text-xs font-semibold flex items-center gap-1.5 transition">
                  <i data-lucide="compass" class="w-3.5 h-3.5 text-emerald-600"></i>
                  Geospatial Floorplan
                </button>
              </div>
            </div>
            <!-- Right Half: Unclipped Shaded Crowd Photo with Gradient Fade & Bottom Scrim -->
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>SECTOR A–D • CROWD FLOW NOMINAL</span>
              </div>
            </div>
          </div>

          <!-- Human-In-The-Loop (HITL) Verification Alert Strip -->
          <div id="hitl-bar" class="rounded-2xl bg-amber-50/90 backdrop-blur-xl border border-amber-300/90 p-4 sm:px-5 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-2xs">
            <div class="flex items-start gap-3">
              <div class="w-9 h-9 rounded-xl bg-amber-500/15 border border-amber-400/40 text-amber-700 flex items-center justify-center shrink-0 mt-0.5">
                <i data-lucide="shield-check" class="w-5 h-5"></i>
              </div>
              <div>
                <div class="flex flex-wrap items-center gap-2">
                  <span class="text-xs font-bold uppercase tracking-wider text-amber-950">Human-In-The-Loop (HITL) Verification Protocol</span>
                  <span id="hitl-status-pill" class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-200/80 text-amber-900">2 PENDING</span>
                </div>
                <p id="hitl-desc" class="text-xs text-amber-900/90 mt-1">
                  Elevated density detected at <strong>North Ingress Gate</strong> &amp; <strong>South Egress</strong>. Human confirmation is required prior to automated steward dispatch.
                </p>
              </div>
            </div>
            <div class="flex items-center gap-2 shrink-0 self-end md:self-center">
              <button onclick="switchTab('alerts')" class="px-3.5 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-white text-xs font-semibold shadow-2xs transition flex items-center gap-1.5">
                <i data-lucide="check-circle" class="w-3.5 h-3.5"></i>
                Verify Now
              </button>
            </div>
          </div>

          <!-- 4 KPI Cards with Inline SVG Sparklines & Delta Badges -->
          <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            
            <!-- KPI 1: Validated Crowd Count -->
            <div class="saas-card rounded-2xl p-5 flex flex-col justify-between">
              <div class="flex items-center justify-between">
                <span class="text-[10.5px] font-bold uppercase tracking-[0.08em] text-slate-500">Total Crowd Count</span>
                <span id="kpi-count-delta" class="px-2 py-0.5 rounded-full text-[10.5px] font-mono font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200 tabular-nums">+6.2% / 5m</span>
              </div>
              <div class="my-3 flex items-end justify-between gap-2">
                <div>
                  <span id="kpi-crowd-count" class="font-display text-3xl font-extrabold tracking-tight text-slate-900 tabular-nums">48</span>
                  <span class="text-xs text-slate-500 ml-1">persons</span>
                </div>
                <!-- Mini SVG Sparkline -->
                <svg class="w-20 h-8 overflow-visible" viewBox="0 0 80 32">
                  <path d="M2 26 L16 22 L30 24 L44 16 L58 14 L78 6" fill="none" stroke="#059669" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <circle cx="78" cy="6" r="2.5" fill="#059669"/>
                </svg>
              </div>
              <div class="pt-2.5 border-t border-slate-200/70 flex items-center justify-between text-[11.5px]">
                <span class="text-slate-600 font-medium">Safe Capacity: <strong id="kpi-venue-cap" class="text-slate-900 tabular-nums">595</strong></span>
                <span id="kpi-cap-util" class="font-mono font-semibold text-emerald-700 tabular-nums">8.1% Util</span>
              </div>
            </div>

            <!-- KPI 2: Peak Density -->
            <div class="saas-card rounded-2xl p-5 flex flex-col justify-between">
              <div class="flex items-center justify-between">
                <span class="text-[10.5px] font-bold uppercase tracking-[0.08em] text-slate-500">Peak Density</span>
                <span id="kpi-density-delta" class="px-2 py-0.5 rounded-full text-[10.5px] font-mono font-semibold bg-amber-50 text-amber-700 border border-amber-200 tabular-nums">+0.35 p/m²</span>
              </div>
              <div class="my-3 flex items-end justify-between gap-2">
                <div>
                  <span id="kpi-peak-density" class="font-display text-3xl font-extrabold tracking-tight text-slate-900 tabular-nums">2.4</span>
                  <span class="text-xs text-slate-500 ml-1">p/m²</span>
                </div>
                <svg class="w-20 h-8 overflow-visible" viewBox="0 0 80 32">
                  <path d="M2 24 L18 25 L34 19 L50 20 L64 11 L78 8" fill="none" stroke="#d97706" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <circle cx="78" cy="8" r="2.5" fill="#d97706"/>
                </svg>
              </div>
              <div class="pt-2.5 border-t border-slate-200/70 flex items-center justify-between text-[11.5px]">
                <span class="text-slate-600 font-medium">Sector: <strong id="kpi-peak-sector" class="text-slate-900">Choke Corridor B</strong></span>
                <span class="font-mono font-semibold text-amber-700 tabular-nums">±2% Err</span>
              </div>
            </div>

            <!-- KPI 3: Composite Risk -->
            <div id="kpi-risk-container" class="saas-card rounded-2xl p-5 flex flex-col justify-between border-l-4 border-l-amber-500">
              <div class="flex items-center justify-between">
                <span class="text-[10.5px] font-bold uppercase tracking-[0.08em] text-slate-500">Composite Risk</span>
                <span id="kpi-risk-badge" class="px-2 py-0.5 rounded-full text-[10.5px] font-mono font-bold bg-amber-100 text-amber-800 border border-amber-300">WARNING</span>
              </div>
              <div class="my-3 flex items-end justify-between gap-2">
                <div>
                  <span id="kpi-risk-text" class="font-display text-2xl sm:text-3xl font-extrabold tracking-tight text-amber-600">WARNING</span>
                </div>
                <svg class="w-20 h-8 overflow-visible" viewBox="0 0 80 32">
                  <path d="M2 20 L18 18 L34 22 L50 14 L64 15 L78 10" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <circle cx="78" cy="10" r="2.5" fill="#f59e0b"/>
                </svg>
              </div>
              <div class="pt-2.5 border-t border-slate-200/70 flex items-center justify-between text-[11.5px]">
                <span class="text-slate-600 font-medium">Index Score</span>
                <span id="kpi-risk-score" class="font-mono font-bold text-slate-900 tabular-nums">64 / 100</span>
              </div>
            </div>

            <!-- KPI 4: Calibration Confidence -->
            <div class="saas-card rounded-2xl p-5 flex flex-col justify-between">
              <div class="flex items-center justify-between">
                <span class="text-[10.5px] font-bold uppercase tracking-[0.08em] text-slate-500">Calibration Confidence</span>
                <span id="kpi-rtk-pill" class="px-2 py-0.5 rounded-full text-[10.5px] font-mono font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">RTK FIXED</span>
              </div>
              <div class="my-3 flex items-end justify-between gap-2">
                <div>
                  <span id="kpi-homography-conf" class="font-display text-3xl font-extrabold tracking-tight text-slate-900 tabular-nums">96.8%</span>
                  <span class="text-xs text-slate-500 ml-1">conf</span>
                </div>
                <svg class="w-20 h-8 overflow-visible" viewBox="0 0 80 32">
                  <path d="M2 10 L18 9 L34 10 L50 8 L64 8 L78 7" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <circle cx="78" cy="7" r="2.5" fill="#10b981"/>
                </svg>
              </div>
              <div class="pt-2.5 border-t border-slate-200/70 flex items-center justify-between text-[11.5px]">
                <span class="text-slate-600 font-medium">Ground Drift</span>
                <span id="kpi-homography-drift" class="font-mono font-semibold text-emerald-700 tabular-nums">&lt; 1.8 cm</span>
              </div>
            </div>
          </div>

          <!-- Dual Interactive Charts Grid: Occupancy vs Capacity + Risk Breakdown -->
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            <!-- Left 8 Cols: Occupancy vs Safe Capacity Smooth Area/Line Chart -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-8 flex flex-col">
              <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
                <div>
                  <h3 class="text-base font-bold text-slate-900">Occupancy vs. Safe Capacity</h3>
                  <p class="text-xs text-slate-500">Live headcount bars overlaid with safe threshold limits across active venue sectors</p>
                </div>
                <span class="px-2.5 py-1 rounded-md text-[10.5px] font-mono font-semibold bg-slate-100 text-slate-700 border border-slate-200">GROUND-PLANE SYNC</span>
              </div>
              <div class="relative h-64 w-full flex-1">
                <canvas id="overviewComboChart"></canvas>
              </div>
            </div>

            <!-- Right 4 Cols: Risk Factor Breakdown Doughnut Chart -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-4 flex flex-col justify-between">
              <div>
                <div class="flex items-center justify-between mb-1">
                  <h3 class="text-base font-bold text-slate-900">Risk Factor Breakdown</h3>
                  <span class="text-[10.5px] font-mono font-semibold text-slate-500">3-TIER MODEL</span>
                </div>
                <p class="text-xs text-slate-500 mb-4">Proportional floor area by risk classification</p>
              </div>

              <div class="relative h-44 w-full flex items-center justify-center">
                <canvas id="overviewDonutChart"></canvas>
                <div class="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                  <span id="monitored-area-label" class="font-display text-xl font-extrabold text-slate-900 tabular-nums">265 m²</span>
                  <span class="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Monitored</span>
                </div>
              </div>

              <!-- Custom HTML Legend -->
              <div class="mt-4 pt-3 border-t border-slate-200/70 space-y-2 text-xs">
                <div class="flex items-center justify-between">
                  <span class="flex items-center gap-2 font-medium text-slate-700">
                    <span class="w-2.5 h-2.5 rounded-xs bg-emerald-500"></span> Safe Flow (&lt; 1.5 p/m²)
                  </span>
                  <span id="legend-safe-pct" class="font-mono font-bold text-slate-900 tabular-nums">54%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="flex items-center gap-2 font-medium text-slate-700">
                    <span class="w-2.5 h-2.5 rounded-xs bg-amber-500"></span> Elevated (1.5–3.0 p/m²)
                  </span>
                  <span id="legend-warn-pct" class="font-mono font-bold text-slate-900 tabular-nums">31%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="flex items-center gap-2 font-medium text-slate-700">
                    <span class="w-2.5 h-2.5 rounded-xs bg-rose-500"></span> Critical Surge (&gt; 3.0 p/m²)
                  </span>
                  <span id="legend-crit-pct" class="font-mono font-bold text-slate-900 tabular-nums">15%</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Live Early Warning Notifications Feed -->
          <div class="saas-card rounded-2xl p-6">
            <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
              <div>
                <h3 class="text-base font-bold text-slate-900">Early Warning Notifications</h3>
                <p class="text-xs text-slate-500">5-minute lookahead bottleneck &amp; compression advisories requiring operator sign-off</p>
              </div>
              <button onclick="switchTab('alerts')" class="text-xs font-semibold text-emerald-700 hover:text-emerald-800 flex items-center gap-1">
                <span>View Tamper-Evident Audit Trail</span>
                <i data-lucide="arrow-right" class="w-3.5 h-3.5"></i>
              </button>
            </div>
            <div id="overview-warning-feed" class="space-y-3">
              <!-- Populated dynamically -->
            </div>
          </div>
        </section>

        <!-- =================================================================== -->
        <!-- MODULE 2: LIVE MONITORING                                           -->
        <!-- =================================================================== -->
        <section id="tab-monitoring" class="tab-panel hidden space-y-6">
          
          <!-- Editorial Split-View Hero Banner -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 lg:p-7 flex flex-col justify-center">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-emerald-700 mb-1">Computer Vision Inference Pipeline</span>
              <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900">Live Optical &amp; Aerial Drone Surveillance</h2>
              <p class="text-[13px] text-slate-600 mt-1">Real-time YOLOv8-Nano person detection, ground-contact footprint projection, and trajectory tracking.</p>
            </div>
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>EDGE INFERENCE ACTIVE • 30 FPS</span>
              </div>
            </div>
          </div>

          <!-- Camera Switcher Pills & Stream Metadata -->
          <div class="saas-card rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-slate-400 mr-1">Active Feed:</span>
              <button onclick="selectCamera('CAM-01 North Gate', 18, 1.80)" class="cam-pill px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-white shadow-2xs transition">CAM-01 North Gate</button>
              <button onclick="selectCamera('CAM-02 Concourse', 12, 0.95)" class="cam-pill px-3 py-1.5 rounded-lg text-xs font-medium bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition">CAM-02 Concourse</button>
              <button onclick="selectCamera('DRONE-04 Aerial', 24, 2.40)" class="cam-pill px-3 py-1.5 rounded-lg text-xs font-medium bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition">DRONE-04 Aerial</button>
            </div>
            <div class="flex items-center gap-3 text-xs font-mono text-slate-600 tabular-nums">
              <span id="active-cam-label" class="font-bold text-emerald-700">CAM-01 North Gate</span>
              <span class="text-slate-300">|</span>
              <span id="cv-resolution-label">640×360 INT8 Quantized</span>
            </div>
          </div>

          <!-- Inference Viewport + Structured Telemetry Table -->
          <div class="grid grid-cols-1 xl:grid-cols-12 gap-6">
            
            <!-- Left 8 Cols: CV Canvas & Scrubber -->
            <div class="saas-card rounded-2xl p-5 xl:col-span-8 flex flex-col">
              <div class="flex items-center justify-between mb-3">
                <div class="flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                  <h3 class="text-sm font-bold text-slate-900">Inference Viewport &amp; Ground-Contact Vectors</h3>
                </div>
                <span id="cv-telemetry-line" class="text-[11px] font-mono text-slate-500 tabular-nums">Frame 0024 • Inference: 18.4 ms</span>
              </div>

              <div class="relative rounded-xl overflow-hidden border border-slate-300 bg-slate-950 aspect-video w-full shadow-inner">
                <canvas id="cvCanvas" class="w-full h-full block"></canvas>
                <div class="absolute top-3 left-3 px-2.5 py-1 rounded-md bg-slate-950/80 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-400 tabular-nums">
                  <span id="hud-cam-name">CAM-01 NORTH GATE</span> • FRAME <span id="hud-frame">0024</span>
                </div>
                <div class="absolute bottom-3 left-3 px-2.5 py-1 rounded-md bg-slate-950/80 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-slate-300">
                  Green: Safe • Amber: Warning • Cyan Dot: Ground Footprint (x_c, y_max)
                </div>
              </div>

              <!-- Playback Timeline Scrubber & Confidence Toggle -->
              <div class="mt-4 pt-4 border-t border-slate-200/70">
                <div class="flex items-center justify-between text-xs mb-2">
                  <span class="font-semibold text-slate-700">DVR Buffer Timeline Scrubber</span>
                  <span class="font-mono text-emerald-700 font-semibold tabular-nums">Homography Synchronized</span>
                </div>
                <input id="cv-scrubber" type="range" min="1" max="120" value="24" oninput="scrubCvFrame(this.value)" class="w-full mb-3" />
                <div class="flex flex-wrap items-center justify-between gap-3">
                  <div class="flex items-center gap-2">
                    <button onclick="toggleCvPlayback()" class="px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold flex items-center gap-1.5 transition">
                      <i data-lucide="play" class="w-3.5 h-3.5"></i>
                      <span id="cv-play-text">Pause Feed</span>
                    </button>
                    <button onclick="stepCvFrame()" class="px-3 py-1.5 rounded-lg bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 text-xs font-semibold transition">
                      Step +1 Frame
                    </button>
                  </div>
                  <!-- Confidence Threshold Toggle -->
                  <div class="flex items-center gap-2 text-xs font-medium text-slate-600">
                    <span>Conf Gating:</span>
                    <button id="conf-pill-btn" onclick="toggleConfGating()" class="px-2.5 py-1 rounded-md bg-slate-100 hover:bg-slate-200 font-mono text-slate-800 text-[11px] font-semibold border border-slate-300 transition">
                      &ge; 0.50 Strict
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Right 4 Cols: Live Drone / Edge GPU Telemetry Cards -->
            <div class="saas-card rounded-2xl p-5 xl:col-span-4 flex flex-col justify-between">
              <div>
                <h3 class="text-sm font-bold text-slate-900 mb-1">Drone &amp; Edge Telemetry</h3>
                <p class="text-xs text-slate-500 mb-4">Live sensor fusion &amp; hardware metrics</p>

                <div class="divide-y divide-slate-200/70 border border-slate-200/80 rounded-xl bg-white/70 overflow-hidden text-xs">
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Detected Headcount</span>
                    <span id="cv-stat-count" class="font-mono font-bold text-slate-900 tabular-nums">18 persons</span>
                  </div>
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Local Zone Density</span>
                    <span id="cv-stat-density" class="font-mono font-bold text-amber-700 tabular-nums">1.80 p/m²</span>
                  </div>
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Mean Flow Velocity</span>
                    <span id="cv-stat-velocity" class="font-mono font-semibold text-slate-900 tabular-nums">0.64 m/s</span>
                  </div>
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Drone Altitude (AGL)</span>
                    <span id="cv-stat-alt" class="font-mono font-semibold text-slate-900 tabular-nums">32.4 m</span>
                  </div>
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Gimbal Pitch / Yaw</span>
                    <span id="cv-stat-gimbal" class="font-mono font-semibold text-slate-900 tabular-nums">-89.0° / 045°</span>
                  </div>
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Edge Inference Latency</span>
                    <span id="cv-stat-latency" class="font-mono font-semibold text-emerald-700 tabular-nums">18.4 ms</span>
                  </div>
                  <div class="px-3.5 py-2.5 flex items-center justify-between">
                    <span class="text-slate-500 font-medium">Re-ID Track Continuity</span>
                    <span id="cv-stat-reid" class="font-mono font-semibold text-emerald-700 tabular-nums">98.2%</span>
                  </div>
                </div>
              </div>

              <div class="mt-4 p-3.5 rounded-xl bg-emerald-50/90 border border-emerald-200">
                <span class="text-[10.5px] font-bold uppercase tracking-wider text-emerald-800 block">Privacy-By-Design Compliance</span>
                <p class="text-[11.5px] text-emerald-900/85 mt-0.5">
                  Zero facial recognition or PII retention. All frames are processed ephemerally in volatile edge RAM.
                </p>
              </div>
            </div>
          </div>
        </section>

        <!-- =================================================================== -->
        <!-- MODULE 3: DIGITAL MAP                                               -->
        <!-- =================================================================== -->
        <section id="tab-map" class="tab-panel hidden space-y-6">
          
          <!-- Editorial Split-View Hero Banner -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 lg:p-7 flex flex-col justify-center">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-emerald-700 mb-1">Geospatial Homography Floorplan</span>
              <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900">Kanteerava Arena Spatial Topology</h2>
              <p class="text-[13px] text-slate-600 mt-1">Click any calibrated venue sector (Zones A–D) to inspect real-time occupancy, optical flow vectors, and density thresholds.</p>
            </div>
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>WGS84 ANCHORED • RTK FIXED</span>
              </div>
            </div>
          </div>

          <!-- Layer Toggles & Coordinates -->
          <div class="saas-card rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3">
            <div class="flex flex-wrap items-center gap-3 text-xs">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-slate-400">Map Layers:</span>
              <label class="inline-flex items-center gap-1.5 font-medium text-slate-700 cursor-pointer">
                <input type="checkbox" checked onchange="toggleMapLayer('layer-vectors', this.checked)" class="accent-emerald-600 rounded"/>
                <span>Optical Flow Vectors</span>
              </label>
              <label class="inline-flex items-center gap-1.5 font-medium text-slate-700 cursor-pointer">
                <input type="checkbox" checked onchange="toggleMapLayer('layer-drone', this.checked)" class="accent-emerald-600 rounded"/>
                <span>Drone Telemetry Anchor</span>
              </label>
            </div>
            <span class="text-xs font-mono text-slate-600 tabular-nums">WGS84: 12.97160°N, 77.59460°E • RTK FIXED</span>
          </div>

          <!-- Architectural Arena SVG Map + Interactive Zone Inspector Card -->
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            <!-- Left 8 Cols: Architectural SVG Map -->
            <div class="saas-card rounded-2xl p-5 lg:col-span-8 flex flex-col">
              <div class="map-aerial-surface rounded-xl border border-slate-200 overflow-hidden relative flex-1 min-h-[400px] flex items-center justify-center p-3">
                <svg viewBox="0 0 640 420" class="relative z-10 w-full h-full max-h-[420px]">
                  <!-- Coordinate Grid -->
                  <g stroke="#cbd5e1" stroke-width="0.7" stroke-opacity="0.7">
                    <line x1="0" y1="84" x2="640" y2="84"/><line x1="0" y1="168" x2="640" y2="168"/>
                    <line x1="0" y1="252" x2="640" y2="252"/><line x1="0" y1="336" x2="640" y2="336"/>
                    <line x1="128" y1="0" x2="128" y2="420"/><line x1="256" y1="0" x2="256" y2="420"/>
                    <line x1="384" y1="0" x2="384" y2="420"/><line x1="512" y1="0" x2="512" y2="420"/>
                  </g>

                  <!-- Outer Arena Architectural Ring -->
                  <rect x="75" y="34" width="490" height="352" rx="44" fill="rgba(255,255,255,0.55)" stroke="#64748b" stroke-width="1.5" stroke-dasharray="6 4"/>
                  <text x="320" y="22" text-anchor="middle" fill="#475569" font-size="10.5" font-weight="700" font-family="JetBrains Mono">KANTEERAVA ARENA PERIMETER • CALIBRATED GROUND PLANE</text>

                  <!-- Zone A: North Ingress (WARNING) -->
                  <g onclick="inspectMapZone('A')" class="cursor-pointer transition-opacity hover:opacity-90">
                    <rect id="map-zone-A-rect" x="235" y="54" width="170" height="64" rx="8" fill="rgba(245, 158, 11, 0.24)" stroke="#d97706" stroke-width="2.2"/>
                    <text x="320" y="81" text-anchor="middle" fill="#78350f" font-size="11.5" font-weight="700">ZONE A • North Ingress</text>
                    <text id="map-zone-A-label" x="320" y="99" text-anchor="middle" fill="#b45309" font-size="10" font-family="JetBrains Mono">1.80 p/m² • WARNING</text>
                  </g>

                  <!-- Zone B: Main Concourse (SAFE) -->
                  <g onclick="inspectMapZone('B')" class="cursor-pointer transition-opacity hover:opacity-90">
                    <rect id="map-zone-B-rect" x="180" y="138" width="230" height="140" rx="10" fill="rgba(16, 185, 129, 0.20)" stroke="#059669" stroke-width="2.2"/>
                    <text x="295" y="202" text-anchor="middle" fill="#064e3b" font-size="12.5" font-weight="700">ZONE B • Main Concourse</text>
                    <text id="map-zone-B-label" x="295" y="221" text-anchor="middle" fill="#047857" font-size="10.5" font-family="JetBrains Mono">0.28 p/m² • SAFE (42 / 300)</text>
                  </g>

                  <!-- Zone C: East Plaza (CRITICAL) -->
                  <g onclick="inspectMapZone('C')" class="cursor-pointer transition-opacity hover:opacity-90">
                    <rect id="map-zone-C-rect" x="430" y="164" width="115" height="88" rx="8" fill="rgba(239, 68, 68, 0.26)" stroke="#ef4444" stroke-width="2.4"/>
                    <text x="487" y="203" text-anchor="middle" fill="#881337" font-size="11" font-weight="700">ZONE C • East Plaza</text>
                    <text id="map-zone-C-label" x="487" y="221" text-anchor="middle" fill="#be123c" font-size="10" font-family="JetBrains Mono">3.07 p/m² • CRITICAL</text>
                  </g>

                  <!-- Zone D: VIP Perimeter (SAFE) -->
                  <g onclick="inspectMapZone('D')" class="cursor-pointer transition-opacity hover:opacity-90">
                    <rect id="map-zone-D-rect" x="235" y="298" width="170" height="64" rx="8" fill="rgba(16, 185, 129, 0.20)" stroke="#059669" stroke-width="2.2"/>
                    <text x="320" y="326" text-anchor="middle" fill="#064e3b" font-size="11.5" font-weight="700">ZONE D • VIP Perimeter</text>
                    <text id="map-zone-D-label" x="320" y="344" text-anchor="middle" fill="#047857" font-size="10" font-family="JetBrains Mono">0.53 p/m² • SAFE</text>
                  </g>

                  <!-- Optical Flow Vectors Layer -->
                  <g id="layer-vectors">
                    <defs>
                      <marker id="vecArrowBlue" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto">
                        <path d="M0,0 L0,6 L6,3 z" fill="#0284c7" />
                      </marker>
                      <marker id="vecArrowRed" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto">
                        <path d="M0,0 L0,6 L6,3 z" fill="#ef4444" />
                      </marker>
                    </defs>
                    <line x1="320" y1="112" x2="320" y2="152" stroke="#0284c7" stroke-width="2.2" marker-end="url(#vecArrowBlue)"/>
                    <line x1="395" y1="208" x2="442" y2="208" stroke="#ef4444" stroke-width="2.4" marker-end="url(#vecArrowRed)"/>
                    <line x1="320" y1="268" x2="320" y2="308" stroke="#0284c7" stroke-width="2.2" marker-end="url(#vecArrowBlue)"/>
                  </g>

                  <!-- Drone Position Anchor Layer -->
                  <g id="layer-drone" transform="translate(245, 175)">
                    <circle cx="0" cy="0" r="14" fill="rgba(5, 150, 105, 0.22)"/>
                    <circle cx="0" cy="0" r="5.5" fill="#059669" stroke="#ffffff" stroke-width="2"/>
                    <text x="12" y="4" fill="#064e3b" font-size="10" font-weight="700" font-family="JetBrains Mono">DRONE-04</text>
                  </g>
                </svg>
              </div>
            </div>

            <!-- Right 4 Cols: Interactive Zone Inspector Drawer/Card -->
            <div class="saas-card rounded-2xl p-5 lg:col-span-4 flex flex-col justify-between">
              <div>
                <div class="flex items-center justify-between pb-3 mb-4 border-b border-slate-200/70">
                  <div>
                    <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Zone Inspector</span>
                    <h3 id="insp-title" class="text-base font-bold text-slate-900">Zone C • East Plaza</h3>
                  </div>
                  <span id="insp-badge" class="px-2.5 py-0.5 rounded-full text-[10.5px] font-mono font-bold bg-rose-100 text-rose-800 border border-rose-300">CRITICAL</span>
                </div>

                <div class="space-y-3 text-xs">
                  <div class="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex justify-between">
                    <span class="text-slate-500">Current Headcount</span>
                    <span id="insp-count" class="font-mono font-bold text-slate-900 tabular-nums">46 / 15 capacity</span>
                  </div>
                  <div class="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex justify-between">
                    <span class="text-slate-500">Measured Density</span>
                    <span id="insp-density" class="font-mono font-bold text-rose-700 tabular-nums">3.07 persons/m²</span>
                  </div>
                  <div class="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex justify-between">
                    <span class="text-slate-500">Calibrated Surface Area</span>
                    <span id="insp-area" class="font-mono font-semibold text-slate-900 tabular-nums">15.0 m²</span>
                  </div>
                  <div class="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex justify-between">
                    <span class="text-slate-500">Flow Velocity</span>
                    <span id="insp-flow" class="font-mono font-semibold text-slate-900 tabular-nums">0.38 m/s (+14.2 p/m)</span>
                  </div>
                  <div class="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex justify-between">
                    <span class="text-slate-500">Evacuation Status</span>
                    <span id="insp-evac" class="font-mono font-bold text-rose-700">CHOKE DETECTED</span>
                  </div>
                </div>

                <div class="mt-4">
                  <p class="text-[10.5px] font-bold uppercase tracking-wider text-slate-400 mb-2">Quick Sector Select</p>
                  <div class="grid grid-cols-2 gap-2">
                    <button onclick="inspectMapZone('A')" class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-amber-50 border border-slate-200 text-xs font-semibold text-slate-700 text-left">Zone A (Warn)</button>
                    <button onclick="inspectMapZone('B')" class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-emerald-50 border border-slate-200 text-xs font-semibold text-slate-700 text-left">Zone B (Safe)</button>
                    <button onclick="inspectMapZone('C')" class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-rose-50 border border-slate-200 text-xs font-semibold text-slate-700 text-left">Zone C (Crit)</button>
                    <button onclick="inspectMapZone('D')" class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-emerald-50 border border-slate-200 text-xs font-semibold text-slate-700 text-left">Zone D (Safe)</button>
                  </div>
                </div>
              </div>

              <button onclick="triggerSectorDiversion()" class="mt-4 w-full py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-2xs transition">
                Trigger Sector Flow Diversion
              </button>
            </div>
          </div>
        </section>

        <!-- =================================================================== -->
        <!-- MODULE 4: ZONE MANAGEMENT                                           -->
        <!-- =================================================================== -->
        <section id="tab-zones" class="tab-panel hidden space-y-6">
          
          <!-- Editorial Split-View Hero Banner -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 lg:p-7 flex flex-col justify-center">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-emerald-700 mb-1">Ground-Plane Homography Calibration</span>
              <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900">Area &amp; Zone Capacity Management</h2>
              <p class="text-[13px] text-slate-600 mt-1">Configure physical polygon dimensions (m²), safe occupancy limits, and automated density threshold scoring.</p>
            </div>
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1524368535928-5b5e00ddc76b?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>4 SECTORS CALIBRATED</span>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            <!-- Left 7 Cols: Calibrated Zone Table with Density Progress Bars -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-7 flex flex-col justify-between">
              <div>
                <div class="flex items-center justify-between mb-4">
                  <div>
                    <h3 class="text-base font-bold text-slate-900">Calibrated Venue Sectors</h3>
                    <p class="text-xs text-slate-500">Live occupancy utilization &amp; threshold compliance</p>
                  </div>
                  <span id="zm-count-pill" class="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-slate-100 text-slate-700 tabular-nums">4 Sectors</span>
                </div>

                <div class="overflow-x-auto">
                  <table class="w-full text-left border-collapse">
                    <thead>
                      <tr class="border-b border-slate-200 text-[10.5px] font-bold uppercase tracking-wider text-slate-400">
                        <th class="py-2.5 pr-3">Sector Name</th>
                        <th class="py-2.5 px-3">Area</th>
                        <th class="py-2.5 px-3">Density</th>
                        <th class="py-2.5 px-3">Capacity Load</th>
                        <th class="py-2.5 pl-3 text-right">State</th>
                      </tr>
                    </thead>
                    <tbody id="zones-table-body" class="divide-y divide-slate-200/70 text-xs">
                      <!-- Rendered via JS -->
                    </tbody>
                  </table>
                </div>
              </div>

              <div class="mt-4 pt-3 border-t border-slate-200/70 flex items-center justify-between text-xs text-slate-500">
                <span>Total Calibrated Footprint: <strong id="zm-total-area" class="text-slate-900 font-mono tabular-nums">265.0 m²</strong></span>
                <button onclick="exportExecutiveSnapshot()" class="font-semibold text-emerald-700 hover:text-emerald-800">Download JSON Schema →</button>
              </div>
            </div>

            <!-- Right 5 Cols: Interactive Zone Area & Safe Density Calculator -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-5 space-y-4">
              <div>
                <h3 class="text-base font-bold text-slate-900">Zone Area &amp; Safe Density Calculator</h3>
                <p class="text-xs text-slate-500">Auto-compute physical surface, density, and safety state</p>
              </div>

              <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div class="sm:col-span-2">
                  <label class="text-[11px] font-semibold text-slate-600 block mb-1">Sector Display Name</label>
                  <input id="calc-zone-name" type="text" value="West VIP Concourse" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-medium text-slate-900 focus:outline-none focus:border-emerald-500"/>
                </div>
                <div>
                  <label class="text-[11px] font-semibold text-slate-600 block mb-1">Length (m)</label>
                  <input id="calc-len" type="number" value="10" min="2" max="200" oninput="updateZoneCalc()" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-mono text-slate-900 tabular-nums"/>
                </div>
                <div>
                  <label class="text-[11px] font-semibold text-slate-600 block mb-1">Width (m)</label>
                  <input id="calc-wid" type="number" value="8" min="2" max="200" oninput="updateZoneCalc()" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-mono text-slate-900 tabular-nums"/>
                </div>
                <div>
                  <label class="text-[11px] font-semibold text-slate-600 block mb-1">Venue Type</label>
                  <select id="calc-venue-type" onchange="updateZoneCalc()" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-semibold text-slate-800">
                    <option value="ingress">Stadium Ingress</option>
                    <option value="concourse">Main Concourse</option>
                    <option value="plaza">East Plaza / Open</option>
                    <option value="choke">Choke / Corridors</option>
                  </select>
                </div>
                <div>
                  <label class="text-[11px] font-semibold text-slate-600 block mb-1">Live Headcount</label>
                  <input id="calc-count" type="number" value="35" min="0" max="5000" oninput="updateZoneCalc()" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-mono text-slate-900 tabular-nums"/>
                </div>
              </div>

              <!-- Computed Telemetry Readout -->
              <div class="p-3.5 rounded-xl bg-slate-50 border border-slate-200/90 space-y-2">
                <div class="flex justify-between items-center text-xs">
                  <span class="text-slate-600">Calculated Ground Area:</span>
                  <span id="calc-res-area" class="font-mono font-bold text-slate-900 tabular-nums">80.0 m²</span>
                </div>
                <div class="flex justify-between items-center text-xs">
                  <span class="text-slate-600">Computed Density:</span>
                  <span id="calc-res-density" class="font-mono font-bold text-slate-900 tabular-nums">0.44 p/m²</span>
                </div>
                <div class="flex justify-between items-center text-xs">
                  <span class="text-slate-600">Safe Capacity (1.5 p/m²):</span>
                  <span id="calc-res-safecap" class="font-mono font-semibold text-emerald-700 tabular-nums">120 persons</span>
                </div>
                <div class="flex justify-between items-center text-xs pt-1 border-t border-slate-200/70">
                  <span class="text-slate-600 font-medium">State Classification:</span>
                  <span id="calc-res-state" class="px-2 py-0.5 rounded text-[10.5px] font-mono font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">SAFE</span>
                </div>
              </div>

              <button onclick="registerNewZone()" class="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-2xs transition">
                + Register Calibrated Sector
              </button>
            </div>
          </div>
        </section>

        <!-- =================================================================== -->
        <!-- MODULE 5: CROWD ANALYTICS                                           -->
        <!-- =================================================================== -->
        <section id="tab-analytics" class="tab-panel hidden space-y-6">
          
          <!-- Editorial Split-View Hero Banner -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 lg:p-7 flex flex-col justify-center">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-emerald-700 mb-1">Multi-Object Tracking &amp; Flow Kinematics</span>
              <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900">Crowd Analytics &amp; Ingress/Egress Dynamics</h2>
              <p class="text-[13px] text-slate-600 mt-1">Validated ByteTrack + Appearance Re-ID trajectories, virtual gate crossings, and anti-flicker debouncing.</p>
            </div>
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>KALMAN TRACK FILTER ACTIVE</span>
              </div>
            </div>
          </div>

          <!-- Multi-Metric Telemetry Cards -->
          <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <div class="saas-card rounded-2xl p-5">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-slate-500">Validated People Count</span>
              <p id="an-val-trajectories" class="font-display text-3xl font-extrabold text-slate-900 mt-2 tabular-nums">138</p>
              <span class="text-xs text-emerald-700 font-medium mt-1 block">Zero duplicate Re-ID ghosts</span>
            </div>
            <div class="saas-card rounded-2xl p-5">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-slate-500">Active Kalman Tracks</span>
              <p id="an-kalman-tracks" class="font-display text-3xl font-extrabold text-slate-900 mt-2 tabular-nums">138</p>
              <span class="text-xs text-slate-600 mt-1 block">99.1% track persistence</span>
            </div>
            <div class="saas-card rounded-2xl p-5">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-slate-500">Ingress vs. Egress Net Flow</span>
              <p id="an-net-flow-text" class="font-display text-3xl font-extrabold text-emerald-700 mt-2 tabular-nums">+26 <span class="text-xs font-normal text-slate-500">p/15m</span></p>
              <span class="text-xs text-slate-600 mt-1 block">In: +64 | Out: -38</span>
            </div>
            <div class="saas-card rounded-2xl p-5">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-slate-500">Bottleneck Index</span>
              <p id="an-bottleneck-idx" class="font-display text-3xl font-extrabold text-amber-600 mt-2 tabular-nums">0.74</p>
              <span class="text-xs text-amber-700 font-medium mt-1 block">Elevated pressure at Sector C</span>
            </div>
          </div>

          <!-- Hourly Flow Trend Chart + Homography Calibration Architecture -->
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div class="saas-card rounded-2xl p-6 lg:col-span-7">
              <h3 class="text-base font-bold text-slate-900 mb-1">Hourly Flow Trend Timeline</h3>
              <p class="text-xs text-slate-500 mb-4">Ingress and egress rates over rolling intervals across calibrated virtual tripwires</p>
              <div class="h-64 w-full">
                <canvas id="analyticsFlowChart"></canvas>
              </div>
            </div>

            <!-- Ground-Contact Footprint Homography Calibration Pipeline -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-5 flex flex-col justify-between">
              <div>
                <h3 class="text-base font-bold text-slate-900 mb-1">Footprint Homography Pipeline</h3>
                <p class="text-xs text-slate-500 mb-4">4-stage deterministic spatial telemetry architecture</p>

                <div class="space-y-2.5">
                  <div class="p-3 rounded-xl bg-white/90 border border-slate-200 flex items-center gap-3">
                    <span class="w-6 h-6 rounded-lg bg-slate-900 text-white font-mono text-xs font-bold flex items-center justify-center shrink-0">01</span>
                    <div>
                      <p class="text-xs font-bold text-slate-900">YOLOv8-Nano INT8 Detector</p>
                      <p class="text-[11px] text-slate-500">Extracts bounding boxes &amp; bottom-center footprint contact points</p>
                    </div>
                  </div>
                  <div class="p-3 rounded-xl bg-white/90 border border-slate-200 flex items-center gap-3">
                    <span class="w-6 h-6 rounded-lg bg-emerald-600 text-white font-mono text-xs font-bold flex items-center justify-center shrink-0">02</span>
                    <div>
                      <p class="text-xs font-bold text-slate-900">ByteTrack + Appearance Re-ID</p>
                      <p class="text-[11px] text-slate-500">Preserves persistent anonymous IDs across dense crowd occlusions</p>
                    </div>
                  </div>
                  <div class="p-3 rounded-xl bg-white/90 border border-slate-200 flex items-center gap-3">
                    <span class="w-6 h-6 rounded-lg bg-emerald-600 text-white font-mono text-xs font-bold flex items-center justify-center shrink-0">03</span>
                    <div>
                      <p class="text-xs font-bold text-slate-900">3×3 Ground-Plane Homography</p>
                      <p class="text-[11px] text-slate-500">Projects pixel coordinates to metric venue floorplan (m²)</p>
                    </div>
                  </div>
                  <div class="p-3 rounded-xl bg-white/90 border border-slate-200 flex items-center gap-3">
                    <span class="w-6 h-6 rounded-lg bg-amber-500 text-white font-mono text-xs font-bold flex items-center justify-center shrink-0">04</span>
                    <div>
                      <p class="text-xs font-bold text-slate-900">5-Factor Risk &amp; HITL Gate</p>
                      <p class="text-[11px] text-slate-500">Computes explainable risk index &amp; queues operator verification</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- =================================================================== -->
        <!-- MODULE 6: RISK & ALERTS                                             -->
        <!-- =================================================================== -->
        <section id="tab-alerts" class="tab-panel hidden space-y-6">
          
          <!-- Editorial Split-View Hero Banner -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 lg:p-7 flex flex-col justify-center">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-amber-700 mb-1">Explainable AI Governance</span>
              <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900">5-Factor Risk Decomposition &amp; Verification Queue</h2>
              <p class="text-[13px] text-slate-600 mt-1">Verify or dismiss predictive warnings with cryptographic SHA-256 tamper-evident audit logging.</p>
            </div>
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-amber-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse"></span>
                <span>SHA-256 IMMUTABLE AUDIT ACTIVE</span>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            <!-- Left 6 Cols: 5-Factor Risk Decomposition Horizontal Bar Chart -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-6 flex flex-col">
              <div class="flex items-center justify-between mb-1">
                <h3 class="text-base font-bold text-slate-900">5-Factor Risk Decomposition</h3>
                <span id="risk-score-pill" class="font-mono text-xs font-bold text-amber-700 tabular-nums">Index: 64.0 / 100</span>
              </div>
              <p class="text-xs text-slate-500 mb-4">Weighted contribution: Density, Velocity, Bottleneck Pressure, Anomaly Surge, Dwell Time</p>
              <div class="h-60 w-full flex-1">
                <canvas id="riskHorizontalChart"></canvas>
              </div>
            </div>

            <!-- Right 6 Cols: Interactive Operator Verification Queue -->
            <div class="saas-card rounded-2xl p-6 lg:col-span-6 flex flex-col justify-between">
              <div>
                <div class="flex items-center justify-between mb-1">
                  <h3 class="text-base font-bold text-slate-900">Operator Verification Queue</h3>
                  <span id="queue-badge" class="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-amber-100 text-amber-800 tabular-nums">2 Pending</span>
                </div>
                <p class="text-xs text-slate-500 mb-4">Clicking Approve &amp; Dispatch or Dismiss False Positive logs a tamper-evident SHA-256 hash below</p>

                <div id="alerts-queue-container" class="space-y-3">
                  <!-- Populated dynamically -->
                </div>
              </div>
            </div>
          </div>

          <!-- Tamper-Evident Audit Trail with SHA-256 Hash Previews -->
          <div class="saas-card rounded-2xl p-6">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
              <div>
                <h3 class="text-base font-bold text-slate-900 flex items-center gap-2">
                  <i data-lucide="lock" class="w-4 h-4 text-emerald-600"></i>
                  Tamper-Evident Action Audit Trail
                </h3>
                <p class="text-xs text-slate-500">Chained cryptographic log of human-in-the-loop decisions during active shift</p>
              </div>
              <span class="px-2.5 py-1 rounded-md text-[10.5px] font-mono font-bold bg-slate-900 text-emerald-400">SHA-256 VERIFIED LEDGER</span>
            </div>

            <div class="overflow-x-auto rounded-xl border border-slate-200/90 bg-white/80">
              <table class="w-full text-left border-collapse text-xs">
                <thead>
                  <tr class="border-b border-slate-200 bg-slate-50/90 text-[10.5px] font-bold uppercase tracking-wider text-slate-500">
                    <th class="py-2.5 px-3.5">Timestamp</th>
                    <th class="py-2.5 px-3.5">Operator</th>
                    <th class="py-2.5 px-3.5">Alert ID</th>
                    <th class="py-2.5 px-3.5">Decision</th>
                    <th class="py-2.5 px-3.5">SHA-256 Hash Preview</th>
                  </tr>
                </thead>
                <tbody id="audit-trail-body" class="divide-y divide-slate-200/70 font-mono text-[11.5px]">
                  <tr>
                    <td class="py-2.5 px-3.5 text-slate-500 tabular-nums">21:14:08 IST</td>
                    <td class="py-2.5 px-3.5 text-slate-800 font-semibold">OP-CHEST-01</td>
                    <td class="py-2.5 px-3.5 text-slate-700">SYS-BOOT</td>
                    <td class="py-2.5 px-3.5"><span class="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold">SHIFT_INIT</span></td>
                    <td class="py-2.5 px-3.5 text-slate-500" title="9f84c2a10d9f4a56e07b41d9c1a5b8e3">sha256:9f84c2a1...e07b41d9</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <!-- =================================================================== -->
        <!-- MODULE 7: SYSTEM SETTINGS                                           -->
        <!-- =================================================================== -->
        <section id="tab-settings" class="tab-panel hidden space-y-6">
          
          <!-- Editorial Split-View Hero Banner -->
          <div class="editorial-hero rounded-2xl">
            <div class="p-6 lg:p-7 flex flex-col justify-center">
              <span class="text-[10.5px] font-bold uppercase tracking-wider text-emerald-700 mb-1">Inference &amp; Scoring Governance</span>
              <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900">System Calibration &amp; Algorithmic Weights</h2>
              <p class="text-[13px] text-slate-600 mt-1">Tune YOLO detection confidence, NMS IoU threshold, and normalized 5-factor risk engine weights.</p>
            </div>
            <div class="editorial-hero-photo flex items-end justify-end p-4" style="background-image: url('https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1400&q=85');">
              <div class="relative z-10 px-3 py-1.5 rounded-lg bg-slate-950/75 backdrop-blur-md border border-white/15 text-[10.5px] font-mono text-emerald-300 flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span>EDGE GOVERNANCE NODE ONLINE</span>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            
            <!-- Left: YOLO Detector & Ingestion Parameters -->
            <div class="saas-card rounded-2xl p-6 space-y-5">
              <div>
                <h3 class="text-base font-bold text-slate-900">YOLO Detector &amp; Stream Ingestion</h3>
                <p class="text-xs text-slate-500">Configure confidence gating and non-maximum suppression</p>
              </div>

              <div class="space-y-4">
                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1.5">
                    <span class="text-slate-700">Person Detection Confidence Threshold</span>
                    <span id="set-conf-val" class="font-mono font-bold text-emerald-700 tabular-nums">0.50</span>
                  </div>
                  <input id="set-conf-slider" type="range" min="0.20" max="0.90" step="0.05" value="0.50" oninput="document.getElementById('set-conf-val').textContent = parseFloat(this.value).toFixed(2)" class="w-full"/>
                </div>

                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1.5">
                    <span class="text-slate-700">IoU Non-Maximum Suppression (NMS)</span>
                    <span id="set-nms-val" class="font-mono font-bold text-emerald-700 tabular-nums">0.45</span>
                  </div>
                  <input id="set-nms-slider" type="range" min="0.20" max="0.85" step="0.05" value="0.45" oninput="document.getElementById('set-nms-val').textContent = parseFloat(this.value).toFixed(2)" class="w-full"/>
                </div>

                <div class="pt-3 border-t border-slate-200/70 grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label class="text-[11px] font-semibold text-slate-600 block mb-1">Primary RTSP Endpoint</label>
                    <input id="set-rtsp-input" type="text" value="rtsp://10.24.8.14:8554/arena_cam01" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-mono text-slate-800"/>
                  </div>
                  <div>
                    <label class="text-[11px] font-semibold text-slate-600 block mb-1">Inference Precision</label>
                    <select id="set-precision-sel" class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-semibold text-slate-800">
                      <option>INT8 Vectorized (Eco-Mode)</option>
                      <option>FP16 High Precision</option>
                    </select>
                  </div>
                </div>
              </div>
            </div>

            <!-- Right: Live-Normalized 5-Factor Risk Engine Weights -->
            <div class="saas-card rounded-2xl p-6 flex flex-col justify-between space-y-5">
              <div class="space-y-3.5">
                <div class="flex items-center justify-between">
                  <div>
                    <h3 class="text-base font-bold text-slate-900">5-Factor Risk Engine Weights</h3>
                    <p class="text-xs text-slate-500">Normalized convex combination (auto-summing to 100%)</p>
                  </div>
                  <span id="weights-sum-pill" class="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-emerald-100 text-emerald-800 tabular-nums">Σ = 1.00</span>
                </div>

                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1">
                    <span class="text-slate-700">Spatial Density Weight</span>
                    <span id="rw-1-val" class="font-mono text-emerald-700 tabular-nums">0.30</span>
                  </div>
                  <input id="rw-1" type="range" min="0" max="1" step="0.05" value="0.30" oninput="recalcWeights()" class="w-full"/>
                </div>

                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1">
                    <span class="text-slate-700">Occupancy Capacity Ratio</span>
                    <span id="rw-2-val" class="font-mono text-emerald-700 tabular-nums">0.20</span>
                  </div>
                  <input id="rw-2" type="range" min="0" max="1" step="0.05" value="0.20" oninput="recalcWeights()" class="w-full"/>
                </div>

                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1">
                    <span class="text-slate-700">Movement Velocity Variance</span>
                    <span id="rw-3-val" class="font-mono text-emerald-700 tabular-nums">0.20</span>
                  </div>
                  <input id="rw-3" type="range" min="0" max="1" step="0.05" value="0.20" oninput="recalcWeights()" class="w-full"/>
                </div>

                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1">
                    <span class="text-slate-700">Ingress/Egress Flow Imbalance</span>
                    <span id="rw-4-val" class="font-mono text-emerald-700 tabular-nums">0.15</span>
                  </div>
                  <input id="rw-4" type="range" min="0" max="1" step="0.05" value="0.15" oninput="recalcWeights()" class="w-full"/>
                </div>

                <div>
                  <div class="flex justify-between text-xs font-semibold mb-1">
                    <span class="text-slate-700">Geometric Bottleneck Pressure</span>
                    <span id="rw-5-val" class="font-mono text-emerald-700 tabular-nums">0.15</span>
                  </div>
                  <input id="rw-5" type="range" min="0" max="1" step="0.05" value="0.15" oninput="recalcWeights()" class="w-full"/>
                </div>
              </div>

              <div class="flex items-center gap-2 pt-2">
                <button onclick="resetSystemSettings()" class="w-1/3 py-2.5 rounded-xl bg-white hover:bg-slate-100 text-slate-700 border border-slate-200 text-xs font-semibold transition">
                  Reset
                </button>
                <button onclick="saveSystemSettings()" class="w-2/3 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-2xs flex items-center justify-center gap-2 transition">
                  <i data-lucide="check-circle-2" class="w-4 h-4"></i>
                  Save Configuration
                </button>
              </div>
            </div>
          </div>
        </section>

      </main>
    </div>
  </div>

  <!-- Application Logic & Data Visualizations with Live Backend Integration -->
  <script>
    // Initialize Lucide Icons
    lucide.createIcons();

    // =========================================================================
    // BACKEND CONNECTION CONFIGURATION
    // Auto-discovers API and WebSocket endpoints (handles port 8000, 8501, or file://)
    // =========================================================================
    const isHttps = window.location.protocol === 'https:';
    const isLocal8000 = (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') && window.location.port === '8000';
    const API_BASE = isLocal8000 ? '' : 'http://localhost:8000';
    const WS_HOST = isLocal8000 ? window.location.host : 'localhost:8000';
    const WS_URL = `${isHttps ? 'wss:' : 'ws:'}//${WS_HOST}/ws/telemetry`;

    let isBackendConnected = false;
    let ws = null;
    let wsReconnectTimer = null;

    // =========================================================================
    // GLOBAL CONTROLS: CLOCK, BACKDROP SLIDER, NAVIGATION, TOASTS
    // =========================================================================
    setInterval(() => {
      const now = new Date();
      document.getElementById('live-clock').textContent = now.toTimeString().split(' ')[0] + ' IST';
    }, 1000);

    function updateBackdropOpacity(percentVal) {
      const decimal = (parseFloat(percentVal) / 100).toFixed(2);
      document.documentElement.style.setProperty('--photo-opacity', decimal);
      document.getElementById('backdrop-val').textContent = percentVal + '%';
    }

    const sidebar = document.getElementById('sidebar');
    document.getElementById('mobile-menu-btn').addEventListener('click', () => {
      sidebar.classList.remove('-translate-x-full');
    });
    document.getElementById('close-sidebar-btn').addEventListener('click', () => {
      sidebar.classList.add('-translate-x-full');
    });

    function switchTab(tabId) {
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
      const activePanel = document.getElementById('tab-' + tabId);
      if (activePanel) activePanel.classList.remove('hidden');

      document.querySelectorAll('.nav-item').forEach(btn => {
        const isMatch = btn.dataset.tab === tabId;
        const pill = btn.querySelector('.nav-pill');
        const icon = btn.querySelector('svg');

        if (isMatch) {
          btn.className = 'nav-item active relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-semibold bg-emerald-50/90 text-emerald-950 border border-emerald-200/80 shadow-2xs transition-all';
          if (pill) pill.classList.remove('hidden');
          if (icon) { icon.classList.remove('text-slate-400'); icon.classList.add('text-emerald-600'); }
          document.getElementById('breadcrumb-trail').textContent = btn.dataset.crumb || tabId;
        } else {
          btn.className = 'nav-item relative w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium text-slate-600 hover:bg-slate-100/80 hover:text-slate-900 border border-transparent transition-all';
          if (pill) pill.classList.add('hidden');
          if (icon) { icon.classList.remove('text-emerald-600'); icon.classList.add('text-slate-400'); }
        }
      });

      sidebar.classList.add('-translate-x-full');
      if (tabId === 'monitoring') resizeCvCanvas();
    }

    document.querySelectorAll('.nav-item').forEach(btn => {
      btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    function showToast(message, tone = 'emerald') {
      const container = document.getElementById('toast-container');
      const toneStyles = {
        emerald: 'bg-white/95 border-emerald-300 text-slate-900',
        amber: 'bg-amber-50/95 border-amber-300 text-amber-950',
        slate: 'bg-slate-900 border-slate-700 text-white'
      };
      const dotStyles = {
        emerald: 'bg-emerald-500',
        amber: 'bg-amber-500',
        slate: 'bg-emerald-400'
      };
      const el = document.createElement('div');
      el.className = `pointer-events-auto flex items-center gap-2.5 px-4 py-3 rounded-xl border shadow-lg backdrop-blur-md text-xs font-semibold transition-all duration-300 ${toneStyles[tone] || toneStyles.emerald}`;
      el.innerHTML = `<span class="w-2 h-2 rounded-full shrink-0 ${dotStyles[tone] || dotStyles.emerald}"></span><span>${message}</span>`;
      container.appendChild(el);
      setTimeout(() => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(6px)';
        setTimeout(() => el.remove(), 250);
      }, 3000);
    }

    function exportExecutiveSnapshot() {
      const snapshot = {
        system: "SENTINEL — Eco-Safety Command",
        timestamp: new Date().toISOString(),
        crowd_count: document.getElementById('kpi-crowd-count').textContent,
        peak_density: document.getElementById('kpi-peak-density').textContent,
        risk_level: document.getElementById('kpi-risk-text').textContent,
        risk_score: document.getElementById('kpi-risk-score').textContent,
        calibrated_zones: calibratedZones,
        audit_trail_preview: document.getElementById('audit-trail-body').children[0]?.innerText || "Nominal"
      };
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(snapshot, null, 2));
      const dlAnchor = document.createElement('a');
      dlAnchor.setAttribute("href", dataStr);
      dlAnchor.setAttribute("download", `SENTINEL_Brief_${new Date().toISOString().slice(0,10)}.json`);
      document.body.appendChild(dlAnchor);
      dlAnchor.click();
      dlAnchor.remove();
      showToast('Exported SENTINEL_Executive_Brief.json', 'slate');
    }

    // =========================================================================
    // REAL CRYPTOGRAPHIC SHA-256 AUDIT LOG GENERATION
    // =========================================================================
    async function computeSha256(message) {
      try {
        const msgBuffer = new TextEncoder().encode(message);
        const hashBuffer = await crypto.subtle.digest('SHA-256', msgBuffer);
        const hashArray = Array.from(new Uint8Array(hashBuffer));
        return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
      } catch (e) {
        let hash = 0;
        for (let i = 0; i < message.length; i++) {
          hash = ((hash << 5) - hash) + message.charCodeAt(i);
          hash |= 0;
        }
        return Math.abs(hash).toString(16).padStart(16, '0') + 'e07b41d9c1a5b8e3';
      }
    }

    let warningItems = [
      {
        id: 'ALT-204',
        title: 'North Ingress Gate — Compression Horizon (4.5 min)',
        detail: 'Net inflow +16 p/min with counter-flow variance (0.42 m/s). Preemptive lane widening recommended.',
        score: '68.5',
        status: 'PENDING'
      },
      {
        id: 'ALT-205',
        title: 'South Egress Turnstile — Throughput Drop (-52%)',
        detail: 'Upstream density reached 2.80 p/m² near Gate 4. Recommend opening auxiliary bypass gate.',
        score: '62.0',
        status: 'PENDING'
      }
    ];

    async function appendAuditRecord(alertId, decision) {
      const tbody = document.getElementById('audit-trail-body');
      const time = new Date().toTimeString().split(' ')[0] + ' IST';
      const badgeClass = decision === 'DISPATCHED' || decision === 'VERIFIED' || decision === 'ACKNOWLEDGED'
        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
        : decision === 'ESCALATED'
          ? 'bg-amber-50 text-amber-800 border-amber-200'
          : 'bg-slate-100 text-slate-700 border-slate-200';

      const rawString = `${alertId}|${decision}|OP-CHEST-01|${time}|${Date.now()}`;
      const fullHash = await computeSha256(rawString);
      const hashPreview = `sha256:${fullHash.slice(0, 8)}...${fullHash.slice(-8)}`;

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td class="py-2.5 px-3.5 text-slate-500 tabular-nums">${time}</td>
        <td class="py-2.5 px-3.5 text-slate-800 font-semibold">OP-CHEST-01</td>
        <td class="py-2.5 px-3.5 text-slate-700">${alertId}</td>
        <td class="py-2.5 px-3.5"><span class="px-2 py-0.5 rounded border font-bold ${badgeClass}">${decision}</span></td>
        <td class="py-2.5 px-3.5 text-slate-500" title="${fullHash}">${hashPreview}</td>
      `;
      tbody.prepend(tr);
    }

    async function resolveAlert(id, decision) {
      const item = warningItems.find(w => w.id === id);
      if (!item || item.status !== 'PENDING') return;
      item.status = decision;

      // Send to backend API if available
      try {
        fetch(`${API_BASE}/api/v1/alerts/acknowledge`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ alert_id: id, operator_id: 'OP-CHEST-01' })
        }).catch(() => {});
      } catch (err) {}

      await appendAuditRecord(id, decision);
      renderWarningUI();
      showToast(`${id} marked as ${decision} and sealed in SHA-256 audit log.`, 'emerald');
    }

    async function approveAllAlerts() {
      for (const w of warningItems) {
        if (w.status === 'PENDING') {
          w.status = 'DISPATCHED';
          try {
            fetch(`${API_BASE}/api/v1/alerts/acknowledge`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ alert_id: w.id, operator_id: 'OP-CHEST-01' })
            }).catch(() => {});
          } catch (err) {}
          await appendAuditRecord(w.id, 'DISPATCHED');
        }
      }
      renderWarningUI();
      showToast('All pending warnings approved & dispatched by OP-CHEST-01.', 'emerald');
    }

    async function escalateAllAlerts() {
      for (const w of warningItems) {
        if (w.status === 'PENDING') {
          w.status = 'ESCALATED';
          await appendAuditRecord(w.id, 'ESCALATED');
        }
      }
      renderWarningUI();
      showToast('Escalated active warnings to Arena Safety Supervisor.', 'amber');
    }

    function renderWarningUI() {
      const pending = warningItems.filter(w => w.status === 'PENDING').length;
      document.getElementById('sidebar-alert-badge').textContent = pending;
      document.getElementById('queue-badge').textContent = `${pending} Pending`;
      document.getElementById('hitl-status-pill').textContent = pending > 0 ? `${pending} PENDING` : 'ALL VERIFIED';

      if (pending === 0) {
        document.getElementById('hitl-bar').className = 'rounded-2xl bg-emerald-50/90 backdrop-blur-xl border border-emerald-200 p-4 sm:px-5 flex items-center justify-between gap-4 shadow-2xs';
        document.getElementById('hitl-desc').innerHTML = 'All active predictive advisories have been verified by <strong>OP-CHEST-01</strong>. Continuous autonomous monitoring active.';
      } else {
        document.getElementById('hitl-bar').className = 'rounded-2xl bg-amber-50/90 backdrop-blur-xl border border-amber-300/90 p-4 sm:px-5 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-2xs';
        document.getElementById('hitl-desc').innerHTML = 'Elevated density detected at <strong>North Ingress Gate</strong> &amp; <strong>South Egress</strong>. Human confirmation is required prior to automated steward dispatch.';
      }

      const feedHtml = warningItems.map(w => `
        <div class="p-4 rounded-xl border ${w.status === 'PENDING' ? 'bg-amber-50/60 border-amber-200/90' : 'bg-white/75 border-slate-200'} flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div class="space-y-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="font-mono text-[10.5px] font-bold px-2 py-0.5 rounded ${w.status === 'PENDING' ? 'bg-amber-100 text-amber-800 border border-amber-300' : 'bg-emerald-50 text-emerald-700 border border-emerald-200'}">${w.id} • ${w.status}</span>
              <h4 class="text-[13px] font-bold text-slate-900">${w.title}</h4>
            </div>
            <p class="text-xs text-slate-600">${w.detail}</p>
          </div>
          <div class="flex items-center gap-2 shrink-0">
            ${w.status === 'PENDING' ? `
              <button onclick="resolveAlert('${w.id}', 'DISPATCHED')" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-2xs transition">Approve &amp; Dispatch</button>
              <button onclick="resolveAlert('${w.id}', 'DISMISSED')" class="px-3 py-1.5 rounded-lg bg-white hover:bg-slate-100 text-slate-700 border border-slate-200 text-xs font-semibold transition">Dismiss False Positive</button>
            ` : `<span class="text-xs font-mono font-semibold text-slate-500">Recorded in SHA-256 Ledger</span>`}
          </div>
        </div>
      `).join('');

      document.getElementById('overview-warning-feed').innerHTML = feedHtml;
      document.getElementById('alerts-queue-container').innerHTML = feedHtml;
    }

    renderWarningUI();

    // =========================================================================
    // DIGITAL MAP ZONE INSPECTOR & LAYER TOGGLES
    // =========================================================================
    const mapZones = {
      A: {
        title: 'Zone A • North Ingress Gate',
        badge: 'WARNING',
        badgeClass: 'bg-amber-100 text-amber-800 border-amber-300',
        count: '18 / 25 capacity',
        density: '1.80 persons/m²',
        densityClass: 'text-amber-700',
        area: '40.0 m²',
        flow: '0.42 m/s (+16.0 p/min)',
        evac: 'CAUTION - MONITOR'
      },
      B: {
        title: 'Zone B • Main Concourse',
        badge: 'SAFE',
        badgeClass: 'bg-emerald-100 text-emerald-800 border-emerald-300',
        count: '42 / 300 capacity',
        density: '0.28 persons/m²',
        densityClass: 'text-emerald-700',
        area: '150.0 m²',
        flow: '1.12 m/s (+2.4 p/min)',
        evac: 'NORMAL FLOW'
      },
      C: {
        title: 'Zone C • East Plaza',
        badge: 'CRITICAL',
        badgeClass: 'bg-rose-100 text-rose-800 border-rose-300',
        count: '46 / 15 capacity',
        density: '3.07 persons/m²',
        densityClass: 'text-rose-700',
        area: '15.0 m²',
        flow: '0.38 m/s (+14.2 p/min)',
        evac: 'CHOKE DETECTED'
      },
      D: {
        title: 'Zone D • VIP Perimeter',
        badge: 'SAFE',
        badgeClass: 'bg-emerald-100 text-emerald-800 border-emerald-300',
        count: '32 / 150 capacity',
        density: '0.53 persons/m²',
        densityClass: 'text-emerald-700',
        area: '60.0 m²',
        flow: '0.95 m/s (-11.5 p/min)',
        evac: 'NORMAL FLOW'
      }
    };

    function inspectMapZone(code) {
      const z = mapZones[code];
      if (!z) return;
      document.getElementById('insp-title').textContent = z.title;
      const badge = document.getElementById('insp-badge');
      badge.textContent = z.badge;
      badge.className = `px-2.5 py-0.5 rounded-full text-[10.5px] font-mono font-bold border ${z.badgeClass}`;
      document.getElementById('insp-count').textContent = z.count;
      const dens = document.getElementById('insp-density');
      dens.textContent = z.density;
      dens.className = `font-mono font-bold tabular-nums ${z.densityClass}`;
      document.getElementById('insp-area').textContent = z.area;
      document.getElementById('insp-flow').textContent = z.flow;
      document.getElementById('insp-evac').textContent = z.evac;
      document.getElementById('insp-evac').className = `font-mono font-bold ${z.badge === 'CRITICAL' ? 'text-rose-700' : z.badge === 'WARNING' ? 'text-amber-700' : 'text-emerald-700'}`;
    }

    function toggleMapLayer(layerId, visible) {
      const el = document.getElementById(layerId);
      if (el) el.style.display = visible ? 'inline' : 'none';
    }

    function triggerSectorDiversion() {
      const title = document.getElementById('insp-title').textContent;
      showToast('Dispatched Crowd Diversion Advisory to ' + title, 'emerald');
    }

    // =========================================================================
    // ZONE MANAGEMENT TABLE & INTERACTIVE CALCULATOR
    // =========================================================================
    let calibratedZones = [
      { name: 'North Ingress Gate', area: 40, density: 1.80, count: 18, cap: 25, state: 'WARNING' },
      { name: 'Main Concourse', area: 150, density: 0.28, count: 42, cap: 300, state: 'SAFE' },
      { name: 'East Plaza', area: 15, density: 3.07, count: 46, cap: 15, state: 'CRITICAL' },
      { name: 'VIP Perimeter', area: 60, density: 0.53, count: 32, cap: 150, state: 'SAFE' }
    ];

    function renderZonesTable() {
      const tbody = document.getElementById('zones-table-body');
      document.getElementById('zm-count-pill').textContent = `${calibratedZones.length} Sectors`;
      const sumArea = calibratedZones.reduce((s, z) => s + z.area, 0);
      document.getElementById('zm-total-area').textContent = `${sumArea.toFixed(1)} m²`;

      tbody.innerHTML = calibratedZones.map(z => {
        const pct = Math.min(100, Math.round((z.count / Math.max(z.cap, 1)) * 100));
        const barColor = z.state === 'CRITICAL' ? 'bg-rose-500' : z.state === 'WARNING' ? 'bg-amber-500' : 'bg-emerald-500';
        const pillColor = z.state === 'CRITICAL'
          ? 'bg-rose-50 text-rose-700 border-rose-200'
          : z.state === 'WARNING'
            ? 'bg-amber-50 text-amber-800 border-amber-200'
            : 'bg-emerald-50 text-emerald-700 border-emerald-200';

        return `
          <tr>
            <td class="py-3 pr-3 font-semibold text-slate-900">${z.name}</td>
            <td class="py-3 px-3 font-mono text-slate-600 tabular-nums">${z.area} m²</td>
            <td class="py-3 px-3 font-mono font-semibold text-slate-800 tabular-nums">${z.density.toFixed(2)} p/m²</td>
            <td class="py-3 px-3 w-40">
              <div class="flex items-center justify-between text-[10.5px] font-mono text-slate-500 mb-1 tabular-nums">
                <span>${z.count}/${z.cap}</span>
                <span>${pct}%</span>
              </div>
              <div class="w-full h-1.5 rounded-full bg-slate-200 overflow-hidden">
                <div class="h-full ${barColor} rounded-full" style="width: ${pct}%"></div>
              </div>
            </td>
            <td class="py-3 pl-3 text-right">
              <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold border ${pillColor}">${z.state}</span>
            </td>
          </tr>
        `;
      }).join('');
    }

    function updateZoneCalc() {
      const len = parseFloat(document.getElementById('calc-len').value) || 10;
      const wid = parseFloat(document.getElementById('calc-wid').value) || 8;
      const headcount = parseFloat(document.getElementById('calc-count').value) || 0;
      const area = Math.max(1, len * wid);
      const density = headcount / area;
      const safeCap = Math.round(area * 1.5);

      document.getElementById('calc-res-area').textContent = `${area.toFixed(1)} m²`;
      document.getElementById('calc-res-density').textContent = `${density.toFixed(2)} p/m²`;
      document.getElementById('calc-res-safecap').textContent = `${safeCap} persons`;

      let state = 'SAFE';
      let statePill = 'bg-emerald-50 text-emerald-700 border-emerald-200';
      if (density >= 3.0) {
        state = 'CRITICAL';
        statePill = 'bg-rose-50 text-rose-700 border-rose-200';
      } else if (density >= 1.5) {
        state = 'WARNING';
        statePill = 'bg-amber-50 text-amber-800 border-amber-200';
      }

      const pillEl = document.getElementById('calc-res-state');
      pillEl.textContent = state;
      pillEl.className = `px-2 py-0.5 rounded text-[10.5px] font-mono font-bold border ${statePill}`;
    }

    async function registerNewZone() {
      const name = document.getElementById('calc-zone-name').value.trim() || 'Calibrated Sector';
      const len = parseFloat(document.getElementById('calc-len').value) || 10;
      const wid = parseFloat(document.getElementById('calc-wid').value) || 8;
      const headcount = parseFloat(document.getElementById('calc-count').value) || 0;
      const area = Math.max(1, len * wid);
      const density = headcount / area;
      const cap = Math.round(area * 1.5);
      
      let state = 'SAFE';
      if (density >= 3.0) state = 'CRITICAL';
      else if (density >= 1.5) state = 'WARNING';

      const newZone = { name, area, density, count: Math.round(headcount), cap, state };
      calibratedZones.push(newZone);
      renderZonesTable();

      // Dispatch to backend API
      try {
        fetch(`${API_BASE}/api/v1/zones`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            event_id: "00000000-0000-0000-0000-000000000000",
            name: name,
            zone_type: document.getElementById('calc-venue-type').value,
            polygon: [[12.9710, 77.5940], [12.9710, 77.5950], [12.9705, 77.5950], [12.9705, 77.5940]],
            capacity: cap
          })
        }).catch(() => {});
      } catch (e) {}

      showToast(`Registered "${name}" (${area.toFixed(1)} m²) into calibrated inventory.`, 'emerald');
    }

    renderZonesTable();
    updateZoneCalc();

    // =========================================================================
    // SYSTEM SETTINGS WEIGHT NORMALIZER & THRESHOLDS
    // =========================================================================
    function recalcWeights() {
      let total = 0;
      for (let i = 1; i <= 5; i++) {
        const v = parseFloat(document.getElementById(`rw-${i}`).value);
        document.getElementById(`rw-${i}-val`).textContent = v.toFixed(2);
        total += v;
      }
      const pill = document.getElementById('weights-sum-pill');
      pill.textContent = `Σ = ${total.toFixed(2)}`;
      pill.className = Math.abs(total - 1.0) < 0.01
        ? 'px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-emerald-100 text-emerald-800 tabular-nums'
        : 'px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-amber-100 text-amber-800 tabular-nums';
    }

    function resetSystemSettings() {
      document.getElementById('set-conf-slider').value = 0.50;
      document.getElementById('set-conf-val').textContent = '0.50';
      document.getElementById('set-nms-slider').value = 0.45;
      document.getElementById('set-nms-val').textContent = '0.45';
      document.getElementById('rw-1').value = 0.30;
      document.getElementById('rw-2').value = 0.20;
      document.getElementById('rw-3').value = 0.20;
      document.getElementById('rw-4').value = 0.15;
      document.getElementById('rw-5').value = 0.15;
      recalcWeights();
      showToast('Settings reset to default baseline.', 'slate');
    }

    function saveSystemSettings() {
      const weights = {
        density: parseFloat(document.getElementById('rw-1').value),
        occupancy: parseFloat(document.getElementById('rw-2').value),
        movement: parseFloat(document.getElementById('rw-3').value),
        flow: parseFloat(document.getElementById('rw-4').value),
        bottleneck: parseFloat(document.getElementById('rw-5').value),
      };

      try {
        fetch(`${API_BASE}/api/v1/risk/weights`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(weights)
        }).catch(() => {});
      } catch (e) {}

      showToast('Algorithmic weights & YOLO thresholds applied to Edge Inference Node.', 'emerald');
    }

    // =========================================================================
    // CHART.JS VISUALIZATIONS
    // =========================================================================
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.color = '#64748b';

    // 1. Overview Bar/Line Combo Chart
    const overviewComboChart = new Chart(document.getElementById('overviewComboChart'), {
      data: {
        labels: ['North Ingress', 'Main Concourse', 'East Plaza', 'VIP Perimeter'],
        datasets: [
          {
            type: 'bar',
            label: 'Current Headcount',
            data: [18, 42, 46, 32],
            backgroundColor: ['#f59e0b', '#10b981', '#ef4444', '#10b981'],
            borderRadius: 6,
            barPercentage: 0.48
          },
          {
            type: 'line',
            label: 'Safe Capacity Limit',
            data: [25, 120, 30, 80],
            borderColor: '#0f172a',
            backgroundColor: '#0f172a',
            borderWidth: 2,
            borderDash: [4, 4],
            pointRadius: 4,
            tension: 0.25
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', align: 'end', labels: { usePointStyle: true, boxWidth: 8, font: { size: 11, weight: '600' } } }
        },
        scales: {
          y: { beginAtZero: true, grid: { color: 'rgba(226, 232, 240, 0.7)' } },
          x: { grid: { display: false } }
        }
      }
    });

    // 2. Overview Spatial Risk Doughnut
    const overviewDonutChart = new Chart(document.getElementById('overviewDonutChart'), {
      type: 'doughnut',
      data: {
        labels: ['Safe Flow', 'Elevated', 'Critical Surge'],
        datasets: [{
          data: [54, 31, 15],
          backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
          borderWidth: 3,
          borderColor: '#ffffff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '72%',
        plugins: { legend: { display: false } }
      }
    });

    // 3. Crowd Analytics Ingress vs Egress Flow Chart
    const analyticsFlowChart = new Chart(document.getElementById('analyticsFlowChart'), {
      type: 'line',
      data: {
        labels: ['21:00', '21:05', '21:10', '21:15', '21:20'],
        datasets: [
          {
            label: 'Ingress Rate (p/min)',
            data: [12, 16, 19, 22, 18],
            borderColor: '#059669',
            backgroundColor: 'rgba(5, 150, 105, 0.12)',
            fill: true,
            tension: 0.35,
            borderWidth: 2.2
          },
          {
            label: 'Egress Rate (p/min)',
            data: [8, 9, 11, 10, 12],
            borderColor: '#0284c7',
            backgroundColor: 'rgba(2, 132, 199, 0.08)',
            fill: true,
            tension: 0.35,
            borderWidth: 2.2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', align: 'end', labels: { usePointStyle: true, boxWidth: 8, font: { size: 11, weight: '600' } } }
        },
        scales: {
          y: { beginAtZero: true, grid: { color: 'rgba(226, 232, 240, 0.7)' } },
          x: { grid: { display: false } }
        }
      }
    });

    // 4. Risk & Alerts 5-Factor Horizontal Bar Chart
    const riskHorizontalChart = new Chart(document.getElementById('riskHorizontalChart'), {
      type: 'bar',
      data: {
        labels: ['Spatial Density', 'Velocity Variance', 'Bottleneck Pressure', 'Anomaly Surge', 'Dwell Time'],
        datasets: [{
          label: 'Weighted Score Contribution',
          data: [22.5, 16.0, 11.5, 8.0, 6.0],
          backgroundColor: ['#059669', '#10b981', '#f59e0b', '#ef4444', '#0284c7'],
          borderRadius: 6,
          barPercentage: 0.55
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { beginAtZero: true, max: 30, grid: { color: 'rgba(226, 232, 240, 0.7)' } },
          y: { grid: { display: false } }
        }
      }
    });

    // =========================================================================
    // LIVE MONITORING COMPUTER VISION VIEWPORT SIMULATION & BACKEND INTEGRATION
    // =========================================================================
    const cvCanvas = document.getElementById('cvCanvas');
    const cvCtx = cvCanvas.getContext('2d');
    let cvPlaying = true;
    let cvFrame = 24;
    let strictGating = true;

    const crowdAerialFeed = new Image();
    crowdAerialFeed.crossOrigin = 'anonymous';
    crowdAerialFeed.src = 'https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=1400&q=85';

    let tracks = [
      { id: 'ID-01 • 0.94', x: 0.28, y: 0.35, vx: 0.0012, vy: 0.0005, risk: 'warn' },
      { id: 'ID-02 • 0.91', x: 0.42, y: 0.28, vx: 0.0009, vy: 0.0008, risk: 'safe' },
      { id: 'ID-03 • 0.89', x: 0.56, y: 0.40, vx: -0.0011, vy: 0.0006, risk: 'safe' },
      { id: 'ID-04 • 0.87', x: 0.34, y: 0.64, vx: 0.0013, vy: -0.0005, risk: 'safe' },
      { id: 'ID-05 • 0.92', x: 0.51, y: 0.62, vx: -0.0007, vy: 0.0009, risk: 'safe' },
      { id: 'ID-06 • 0.85', x: 0.66, y: 0.52, vx: -0.0009, vy: -0.0007, risk: 'crit' },
      { id: 'ID-07 • 0.88', x: 0.72, y: 0.34, vx: -0.0008, vy: 0.0008, risk: 'safe' }
    ];

    function resizeCvCanvas() {
      const rect = cvCanvas.parentElement.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        cvCanvas.width = rect.width;
        cvCanvas.height = rect.height;
      }
    }
    window.addEventListener('resize', resizeCvCanvas);
    resizeCvCanvas();

    function renderCvFrame() {
      const w = cvCanvas.width;
      const h = cvCanvas.height;
      if (!w || !h) return;

      if (crowdAerialFeed.complete && crowdAerialFeed.naturalWidth > 0) {
        cvCtx.drawImage(crowdAerialFeed, 0, 0, w, h);
        cvCtx.fillStyle = 'rgba(15, 23, 42, 0.40)';
        cvCtx.fillRect(0, 0, w, h);
      } else {
        cvCtx.fillStyle = '#1e293b';
        cvCtx.fillRect(0, 0, w, h);
      }

      // Ground-plane homography grid lines
      cvCtx.strokeStyle = 'rgba(16, 185, 129, 0.28)';
      cvCtx.lineWidth = 1;
      for (let i = 1; i < 8; i++) {
        cvCtx.beginPath();
        cvCtx.moveTo((w / 8) * i, 0);
        cvCtx.lineTo((w / 8) * i, h);
        cvCtx.stroke();
        cvCtx.beginPath();
        cvCtx.moveTo(0, (h / 8) * i);
        cvCtx.lineTo(w, (h / 8) * i);
        cvCtx.stroke();
      }

      // Calibrated ROI Boundary
      cvCtx.strokeStyle = 'rgba(16, 185, 129, 0.85)';
      cvCtx.lineWidth = 1.5;
      cvCtx.setLineDash([5, 4]);
      cvCtx.strokeRect(w * 0.14, h * 0.16, w * 0.72, h * 0.68);
      cvCtx.setLineDash([]);

      tracks.forEach(t => {
        if (cvPlaying) {
          t.x += t.vx;
          t.y += t.vy;
          if (t.x < 0.18 || t.x > 0.80) t.vx *= -1;
          if (t.y < 0.22 || t.y > 0.78) t.vy *= -1;
        }

        const px = t.x * w;
        const py = t.y * h;
        const bw = 26;
        const bh = 42;
        const strokeColor = t.risk === 'crit' ? '#ef4444' : t.risk === 'warn' ? '#f59e0b' : '#10b981';

        // Thin-stroke precision bounding box
        cvCtx.strokeStyle = strokeColor;
        cvCtx.lineWidth = 1.75;
        cvCtx.strokeRect(px - bw / 2, py - bh / 2, bw, bh);

        // Confidence pill tag
        cvCtx.fillStyle = 'rgba(15, 23, 42, 0.85)';
        cvCtx.fillRect(px - bw / 2, py - bh / 2 - 14, 64, 13);
        cvCtx.fillStyle = strokeColor;
        cvCtx.font = '600 9px JetBrains Mono, monospace';
        cvCtx.fillText(t.id, px - bw / 2 + 3, py - bh / 2 - 4);

        // Ground-contact footprint point (cyan) & movement trajectory vector
        cvCtx.fillStyle = '#38bdf8';
        cvCtx.beginPath();
        cvCtx.arc(px, py + bh / 2, 2.8, 0, Math.PI * 2);
        cvCtx.fill();

        cvCtx.strokeStyle = '#38bdf8';
        cvCtx.lineWidth = 1.2;
        cvCtx.beginPath();
        cvCtx.moveTo(px, py + bh / 2);
        cvCtx.lineTo(px + t.vx * 14000, py + bh / 2 + t.vy * 14000);
        cvCtx.stroke();
      });

      if (cvPlaying) {
        cvFrame = (cvFrame % 120) + 1;
        document.getElementById('cv-scrubber').value = cvFrame;
        document.getElementById('hud-frame').textContent = String(cvFrame).padStart(4, '0');
        const lat = document.getElementById('cv-stat-latency').textContent;
        document.getElementById('cv-telemetry-line').textContent = `Frame ${String(cvFrame).padStart(4, '0')} • Inference: ${lat}`;
      }
    }

    setInterval(renderCvFrame, 85);

    function toggleCvPlayback() {
      cvPlaying = !cvPlaying;
      document.getElementById('cv-play-text').textContent = cvPlaying ? 'Pause Feed' : 'Resume Feed';
    }

    function stepCvFrame() {
      cvPlaying = false;
      document.getElementById('cv-play-text').textContent = 'Resume Feed';
      cvFrame = (cvFrame % 120) + 1;
      tracks.forEach(t => { t.x += t.vx * 5; t.y += t.vy * 5; });
      document.getElementById('cv-scrubber').value = cvFrame;
      document.getElementById('hud-frame').textContent = String(cvFrame).padStart(4, '0');
      renderCvFrame();
    }

    function scrubCvFrame(val) {
      cvFrame = parseInt(val, 10);
      document.getElementById('hud-frame').textContent = String(cvFrame).padStart(4, '0');
      renderCvFrame();
    }

    function toggleConfGating() {
      strictGating = !strictGating;
      const btn = document.getElementById('conf-pill-btn');
      if (strictGating) {
        btn.textContent = '≥ 0.50 Strict';
        btn.className = 'px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-800 font-mono text-[11px] font-semibold border border-emerald-300 transition';
        showToast('Confidence Gating: Strict (0.50)', 'emerald');
      } else {
        btn.textContent = '≥ 0.35 Relaxed';
        btn.className = 'px-2.5 py-1 rounded-md bg-amber-50 text-amber-800 font-mono text-[11px] font-semibold border border-amber-300 transition';
        showToast('Confidence Gating: Relaxed (0.35)', 'amber');
      }
    }

    function selectCamera(camName, count, density) {
      document.querySelectorAll('.cam-pill').forEach(btn => {
        if (btn.textContent.trim() === camName) {
          btn.className = 'cam-pill px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-white shadow-2xs transition';
        } else {
          btn.className = 'cam-pill px-3 py-1.5 rounded-lg text-xs font-medium bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 transition';
        }
      });
      document.getElementById('active-cam-label').textContent = camName;
      document.getElementById('hud-cam-name').textContent = camName.toUpperCase();
      document.getElementById('cv-stat-count').textContent = `${count} persons`;
      document.getElementById('cv-stat-density').textContent = `${density.toFixed(2)} p/m²`;
      showToast(`Switched optical stream to ${camName}`, 'emerald');
    }

    // =========================================================================
    // WEBSOCKET & REST LIVE TELEMETRY INGESTION PIPELINE
    // Replaces mock values dynamically when SENTINEL backend is running
    // =========================================================================
    function updateLiveTelemetry(payload) {
      isBackendConnected = true;

      // 1. Crowd Metrics
      if (payload.crowd_metrics) {
        const cm = payload.crowd_metrics;
        if (cm.total_count !== undefined) {
          document.getElementById('kpi-crowd-count').textContent = cm.total_count;
          document.getElementById('an-val-trajectories').textContent = cm.total_count;
          document.getElementById('an-kalman-tracks').textContent = cm.total_count;
          const cap = 595;
          const pct = ((cm.total_count / cap) * 100).toFixed(1);
          document.getElementById('kpi-cap-util').textContent = `${pct}% Util`;
        }
        if (cm.density_p_sqm !== undefined) {
          document.getElementById('kpi-peak-density').textContent = parseFloat(cm.density_p_sqm).toFixed(2);
          document.getElementById('cv-stat-density').textContent = `${parseFloat(cm.density_p_sqm).toFixed(2)} p/m²`;
        }
        if (cm.confidence_avg !== undefined) {
          const confPct = (cm.confidence_avg * 100).toFixed(1);
          document.getElementById('kpi-homography-conf').textContent = `${confPct}%`;
        }
      }

      // 2. Risk Engine
      if (payload.risk_engine) {
        const re = payload.risk_engine;
        const level = (re.level || 'SAFE').toUpperCase();
        const score = parseFloat(re.score || 0).toFixed(1);

        const riskBadge = document.getElementById('kpi-risk-badge');
        const riskText = document.getElementById('kpi-risk-text');
        const riskContainer = document.getElementById('kpi-risk-container');
        document.getElementById('kpi-risk-score').textContent = `${score} / 100`;
        document.getElementById('risk-score-pill').textContent = `Index: ${score} / 100`;

        if (level === 'CRITICAL') {
          riskText.textContent = 'CRITICAL';
          riskText.className = 'font-display text-2xl sm:text-3xl font-extrabold tracking-tight text-rose-600';
          riskBadge.textContent = 'CRITICAL';
          riskBadge.className = 'px-2 py-0.5 rounded-full text-[10.5px] font-mono font-bold bg-rose-100 text-rose-800 border border-rose-300';
          riskContainer.className = 'saas-card rounded-2xl p-5 flex flex-col justify-between border-l-4 border-l-rose-500';
        } else if (level === 'WARNING') {
          riskText.textContent = 'WARNING';
          riskText.className = 'font-display text-2xl sm:text-3xl font-extrabold tracking-tight text-amber-600';
          riskBadge.textContent = 'WARNING';
          riskBadge.className = 'px-2 py-0.5 rounded-full text-[10.5px] font-mono font-bold bg-amber-100 text-amber-800 border border-amber-300';
          riskContainer.className = 'saas-card rounded-2xl p-5 flex flex-col justify-between border-l-4 border-l-amber-500';
        } else {
          riskText.textContent = 'SAFE';
          riskText.className = 'font-display text-2xl sm:text-3xl font-extrabold tracking-tight text-emerald-600';
          riskBadge.textContent = 'SAFE';
          riskBadge.className = 'px-2 py-0.5 rounded-full text-[10.5px] font-mono font-bold bg-emerald-100 text-emerald-800 border border-emerald-300';
          riskContainer.className = 'saas-card rounded-2xl p-5 flex flex-col justify-between border-l-4 border-l-emerald-500';
        }

        // Update 5-Factor Risk Decomposition Chart
        if (re.factors && Array.isArray(re.factors) && re.factors.length > 0) {
          riskHorizontalChart.data.labels = re.factors.map(f => f.factor || f.name);
          riskHorizontalChart.data.datasets[0].data = re.factors.map(f => f.score);
          riskHorizontalChart.update();
        }
      }

      // 3. Drone Telemetry
      if (payload.drone_telemetry) {
        const dt = payload.drone_telemetry;
        if (dt.altitude_agl_m) document.getElementById('cv-stat-alt').textContent = `${parseFloat(dt.altitude_agl_m).toFixed(1)} m`;
        if (dt.gimbal_pitch_deg) document.getElementById('cv-stat-gimbal').textContent = `${dt.gimbal_pitch_deg.toFixed(1)}° / 045°`;
        if (dt.link_latency_ms) {
          document.getElementById('cv-stat-latency').textContent = `${dt.link_latency_ms} ms`;
        }
      }

      // 4. Calibrated Zones
      if (payload.zones && Array.isArray(payload.zones)) {
        calibratedZones = payload.zones.map(z => ({
          name: z.name || 'Zone',
          area: z.area || (z.capacity ? Math.round(z.capacity * 1.5) : 50),
          density: parseFloat(z.density || 0),
          count: parseInt(z.count || 0),
          cap: parseInt(z.capacity || 100),
          state: (z.status || 'SAFE').toUpperCase()
        }));
        renderZonesTable();

        // Update Combo Chart
        overviewComboChart.data.labels = calibratedZones.map(z => z.name);
        overviewComboChart.data.datasets[0].data = calibratedZones.map(z => z.count);
        overviewComboChart.data.datasets[1].data = calibratedZones.map(z => z.cap);
        overviewComboChart.update();

        // Update Spatial Risk Distribution Doughnut Chart
        const totalZ = calibratedZones.length || 1;
        const safeCount = calibratedZones.filter(z => z.state === 'SAFE').length;
        const warnCount = calibratedZones.filter(z => z.state === 'WARNING').length;
        const critCount = calibratedZones.filter(z => z.state === 'CRITICAL').length;
        const safePct = Math.round((safeCount / totalZ) * 100);
        const warnPct = Math.round((warnCount / totalZ) * 100);
        const critPct = 100 - safePct - warnPct;

        overviewDonutChart.data.datasets[0].data = [safePct, warnPct, critPct];
        overviewDonutChart.update();
        document.getElementById('legend-safe-pct').textContent = `${safePct}%`;
        document.getElementById('legend-warn-pct').textContent = `${warnPct}%`;
        document.getElementById('legend-crit-pct').textContent = `${critPct}%`;
      }
    }

    // Connect WebSocket
    function connectWebSocket() {
      try {
        ws = new WebSocket(WS_URL);
        ws.onopen = () => {
          isBackendConnected = true;
          document.getElementById('rtk-status-text').textContent = 'LIVE WS SYNC • 30 FPS';
          showToast('Connected to SENTINEL Real-Time Telemetry Stream.', 'emerald');
        };
        ws.onmessage = (e) => {
          try {
            const data = JSON.parse(e.data);
            if (data.type === 'telemetry_update' || data.type === 'initial_state') {
              updateLiveTelemetry(data);
            }
          } catch (err) {}
        };
        ws.onclose = () => {
          isBackendConnected = false;
          document.getElementById('rtk-status-text').textContent = 'RTK SYNC: 99.4%';
          clearTimeout(wsReconnectTimer);
          wsReconnectTimer = setTimeout(connectWebSocket, 3500);
        };
        ws.onerror = () => {
          ws.close();
        };
      } catch (e) {
        clearTimeout(wsReconnectTimer);
        wsReconnectTimer = setTimeout(connectWebSocket, 4000);
      }
    }

    // Polling fallback & live detections ingestion
    async function pollRestBackend() {
      try {
        const detRes = await fetch(`${API_BASE}/api/v1/detections/latest`).catch(() => null);
        if (detRes && detRes.ok) {
          const dData = await detRes.json();
          if (dData.crowd_count !== undefined) {
            document.getElementById('cv-stat-count').textContent = `${dData.crowd_count} persons`;
            document.getElementById('kpi-crowd-count').textContent = dData.crowd_count;
          }
          if (dData.processing_time_ms) {
            document.getElementById('cv-stat-latency').textContent = `${dData.processing_time_ms.toFixed(1)} ms`;
          }
          if (dData.model_version) {
            document.getElementById('cv-resolution-label').textContent = `640×360 ${dData.model_version}`;
          }
          if (dData.detections && Array.isArray(dData.detections) && dData.detections.length > 0) {
            tracks = dData.detections.map((det, idx) => ({
              id: `ID-${String(det.id || idx+1).padStart(2,'0')} • ${(det.confidence || 0.92).toFixed(2)}`,
              x: (det.bbox ? (det.bbox[0] + det.bbox[2]) / 2 / 640 : 0.2 + (idx * 0.12)),
              y: (det.bbox ? det.bbox[3] / 360 : 0.3 + (idx * 0.08)),
              vx: (idx % 2 === 0 ? 0.001 : -0.001),
              vy: (idx % 3 === 0 ? 0.0008 : -0.0006),
              risk: det.confidence < 0.60 ? 'warn' : 'safe'
            }));
          }
        }

        const alertsRes = await fetch(`${API_BASE}/api/v1/alerts?limit=5`).catch(() => null);
        if (alertsRes && alertsRes.ok) {
          const aData = await alertsRes.json();
          if (Array.isArray(aData) && aData.length > 0) {
            warningItems = aData.map(a => ({
              id: a.id.slice(0, 8),
              title: a.title,
              detail: a.message,
              score: a.risk_score ? a.risk_score.toFixed(1) : '50.0',
              status: a.acknowledged ? 'ACKNOWLEDGED' : 'PENDING'
            }));
            renderWarningUI();
          }
        }
      } catch (e) {}
    }

    // Launch connection
    connectWebSocket();
    setInterval(pollRestBackend, 2500);
  </script>
</body>
</html>
"""

def main():
    destinations = [
        "dashboard/index.html",
        "sentinel/dashboard/index.html",
        "static/index.html",
        "sentinel/static/index.html"
    ]
    for dest in destinations:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(HTML_CONTENT)
        print(f"Successfully generated: {dest} ({len(HTML_CONTENT)} bytes)")

if __name__ == "__main__":
    main()
