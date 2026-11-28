"""
Generates 4 high-contrast, photorealistic aerial crowd-safety surveillance photographs
using PIL, numpy, and OpenCV. Zero external network calls required.
Saves to dashboard/assets/ and sentinel/dashboard/assets/.
"""

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from pathlib import Path


def create_overview_crowd_photo(w=1440, h=810) -> Image.Image:
    """Generate high-altitude stadium plaza & arena crowd surveillance image."""
    np.random.seed(42)
    # 1. Base terrain: modern architectural plaza concrete & granite pavers
    img_arr = np.zeros((h, w, 3), dtype=np.uint8)
    # Background gradient: pale slate-sand ground
    y_coords, x_coords = np.mgrid[0:h, 0:w]
    base_lum = (200 + 25 * np.sin(x_coords / 350.0) * np.cos(y_coords / 280.0)).astype(np.uint8)
    img_arr[:, :, 0] = np.clip(base_lum - 10, 160, 230) # R
    img_arr[:, :, 1] = np.clip(base_lum - 5, 165, 235)  # G
    img_arr[:, :, 2] = np.clip(base_lum + 10, 175, 245) # B

    img = Image.fromarray(img_arr)
    draw = ImageDraw.Draw(img, "RGBA")

    # 2. Architectural landscaping, plaza geometry & stadium curves
    # Grand stadium curved structure
    draw.arc([-200, -300, 900, 700], start=10, end=110, fill=(71, 85, 105, 240), width=45)
    draw.arc([-180, -280, 880, 680], start=10, end=110, fill=(148, 163, 184, 255), width=18)
    draw.arc([-160, -260, 860, 660], start=12, end=108, fill=(30, 41, 59, 200), width=8)

    # Landscaped lawn zones (lush emerald green)
    draw.polygon([(0, 0), (380, 0), (280, 220), (0, 310)], fill=(74, 150, 90, 210))
    draw.polygon([(1150, 0), (w, 0), (w, 360), (1220, 260)], fill=(65, 140, 80, 210))
    draw.polygon([(0, 620), (320, 580), (450, h), (0, h)], fill=(70, 145, 85, 210))
    draw.polygon([(1050, h), (1250, 640), (w, 680), (w, h)], fill=(72, 148, 88, 210))

    # Paved pedestrian promenades (linear granite strips)
    for x in range(350, 1200, 110):
        draw.line([(x, 0), (x - 80, h)], fill=(226, 232, 240, 180), width=4)
    for y in range(80, h, 90):
        draw.line([(0, y), (w, y)], fill=(203, 213, 225, 120), width=3)

    # Main concourse boulevard (central corridor)
    draw.polygon([(460, 0), (740, 0), (840, h), (520, h)], fill=(235, 240, 245, 150))
    draw.line([(600, 0), (680, h)], fill=(16, 185, 129, 140), width=3) # central guide

    # 3. Crowd generation: 8,000+ realistic pedestrian dots with micro-shadows
    # Heads: dark charcoal/brown/navy with subtle skin/clothing highlights
    # Shadows: offset to southeast (sun from northwest)
    shadow_dx, shadow_dy = 3, 4

    def place_crowd_stream(cx, cy, count, rx, ry, density_bias=1.0):
        xs = np.random.normal(cx, rx, count)
        ys = np.random.normal(cy, ry, count)
        valid = (xs >= 10) & (xs < w - 10) & (ys >= 10) & (ys < h - 10)
        xs, ys = xs[valid], ys[valid]
        
        # Shadows first
        for px, py in zip(xs, ys):
            draw.ellipse([px + shadow_dx - 2, py + shadow_dy - 2, px + shadow_dx + 2, py + shadow_dy + 2], fill=(15, 23, 42, 110))
        # Clothing / heads
        colors = [
            (30, 41, 59, 255), (15, 23, 42, 255), (51, 65, 85, 255), # darks
            (5, 150, 105, 240), (16, 185, 129, 240),                 # emerald highlights
            (217, 119, 6, 230), (225, 29, 72, 220),                  # amber & rose
            (248, 250, 252, 255), (226, 232, 240, 255)              # light jackets
        ]
        for px, py in zip(xs, ys):
            c = colors[np.random.randint(0, len(colors))]
            sz = np.random.uniform(1.8, 3.2)
            draw.ellipse([px - sz, py - sz, px + sz, py + sz], fill=c)

    # Dense central plaza gathering
    place_crowd_stream(640, 380, 2600, 140, 120)
    # Main ingress stream walking upwards
    place_crowd_stream(580, 600, 1800, 80, 160)
    # North gate entry funnel
    place_crowd_stream(680, 160, 1400, 70, 110)
    # East stadium turnstiles
    place_crowd_stream(980, 420, 1600, 110, 100)
    # West concourse corridor
    place_crowd_stream(360, 450, 1200, 80, 90)

    # 4. Calibrated Safety Zone Polygons (Tactical Overlay)
    # Sector A (North Entry - Safe)
    draw.polygon([(520, 80), (820, 70), (840, 260), (510, 250)], outline=(16, 185, 129, 230), width=3)
    # Sector B (Plaza Central - Warning Density)
    draw.polygon([(480, 270), (860, 280), (890, 520), (460, 510)], outline=(245, 158, 11, 230), width=3)
    # Sector C (Main Concourse Ingress - Safe)
    draw.polygon([(460, 530), (890, 540), (840, 760), (490, 750)], outline=(16, 185, 129, 230), width=3)
    # Sector D (East Turnstile Funnel - Critical Choke)
    draw.polygon([(880, 340), (1120, 330), (1140, 500), (900, 510)], outline=(239, 68, 68, 230), width=3)

    # 5. Tactical Drone Telemetry HUD (High Contrast Emerald / Slate)
    # Crosshair at center
    ch_x, ch_y = 660, 400
    draw.line([(ch_x - 30, ch_y), (ch_x - 8, ch_y)], fill=(5, 150, 105, 230), width=2)
    draw.line([(ch_x + 8, ch_y), (ch_x + 30, ch_y)], fill=(5, 150, 105, 230), width=2)
    draw.line([(ch_x, ch_y - 30), (ch_x, ch_y - 8)], fill=(5, 150, 105, 230), width=2)
    draw.line([(ch_x, ch_y + 8), (ch_x, ch_y + 30)], fill=(5, 150, 105, 230), width=2)
    draw.ellipse([ch_x - 14, ch_y - 14, ch_x + 14, ch_y + 14], outline=(5, 150, 105, 180), width=2)

    # Top-right HUD info box
    draw.rectangle([w - 290, 20, w - 20, 85], fill=(15, 23, 42, 210), outline=(16, 185, 129, 180), width=2)
    draw.text((w - 275, 28), "SENTINEL AERIAL HUD • SENTRY-01", fill=(167, 243, 208))
    draw.text((w - 275, 46), "ALT: 48.5m AGL  |  HEADING: 014° N", fill=(255, 255, 255))
    draw.text((w - 275, 64), "GSD: 0.042 m/px |  RTK: FIXED (21 SAT)", fill=(16, 185, 129))

    # Corner brackets (Viewfinder style)
    c_len, c_pad = 40, 16
    draw.line([(c_pad, c_pad), (c_pad + c_len, c_pad)], fill=(15, 23, 42, 220), width=4)
    draw.line([(c_pad, c_pad), (c_pad, c_pad + c_len)], fill=(15, 23, 42, 220), width=4)
    draw.line([(w - c_pad, c_pad), (w - c_pad - c_len, c_pad)], fill=(15, 23, 42, 220), width=4)
    draw.line([(w - c_pad, c_pad), (w - c_pad, c_pad + c_len)], fill=(15, 23, 42, 220), width=4)
    draw.line([(c_pad, h - c_pad), (c_pad + c_len, h - c_pad)], fill=(15, 23, 42, 220), width=4)
    draw.line([(c_pad, h - c_pad), (c_pad, h - c_pad - c_len)], fill=(15, 23, 42, 220), width=4)
    draw.line([(w - c_pad, h - c_pad), (w - c_pad - c_len, h - c_pad)], fill=(15, 23, 42, 220), width=4)
    draw.line([(w - c_pad, h - c_pad), (w - c_pad, h - c_pad - c_len)], fill=(15, 23, 42, 220), width=4)

    # Crispness boost: enhance contrast & sharpness
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.15)
    sharpener = ImageEnhance.Sharpness(img)
    img = sharpener.enhance(1.20)
    return img


def create_drone_nadir_photo(w=1440, h=810) -> Image.Image:
    """Generate straight-down (nadir) drone surveillance corridor view."""
    np.random.seed(101)
    img_arr = np.full((h, w, 3), 215, dtype=np.uint8)
    # Paved asphalt & light tactile walking pavers
    y, x = np.mgrid[0:h, 0:w]
    texture = ((x % 60 < 2) | (y % 60 < 2)).astype(np.uint8) * 18
    img_arr = np.clip(img_arr - texture[:, :, None], 180, 240)
    img = Image.fromarray(img_arr)
    draw = ImageDraw.Draw(img, "RGBA")

    # Pedestrian corridor borders (high-contrast yellow/black tactile warning curbs)
    draw.rectangle([180, 0, 210, h], fill=(245, 158, 11, 230))
    draw.rectangle([w - 210, 0, w - 180, h], fill=(245, 158, 11, 230))
    for y_stripe in range(0, h, 40):
        draw.polygon([(180, y_stripe), (210, y_stripe + 20), (210, y_stripe + 40), (180, y_stripe + 20)], fill=(15, 23, 42, 255))
        draw.polygon([(w - 210, y_stripe), (w - 180, y_stripe + 20), (w - 180, y_stripe + 40), (w - 210, y_stripe + 20)], fill=(15, 23, 42, 255))

    # Dense directional crowd flowing North (upwards)
    def place_flow(cx, cy, count, rx, ry, col):
        xs = np.random.normal(cx, rx, count)
        ys = np.random.normal(cy, ry, count)
        valid = (xs >= 230) & (xs < w - 230) & (ys >= 20) & (ys < h - 20)
        xs, ys = xs[valid], ys[valid]
        for px, py in zip(xs, ys):
            # shadow north-west
            draw.ellipse([px - 4, py - 3, px, py + 1], fill=(15, 23, 42, 90))
            # person
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
            # tiny tracking box around select persons
            if np.random.rand() < 0.18:
                draw.rectangle([px - 7, py - 7, px + 7, py + 7], outline=(16, 185, 129, 220), width=1)
                # velocity vector line
                draw.line([(px, py), (px + np.random.uniform(-1, 1), py - 12)], fill=(16, 185, 129, 240), width=2)

    place_flow(w // 2 - 120, h // 2, 2200, 160, 320, (30, 41, 59, 255))
    place_flow(w // 2 + 120, h // 2, 2400, 160, 320, (15, 23, 42, 255))

    # Centerline divider and flow arrows
    for y_a in range(80, h, 140):
        draw.polygon([(w // 2, y_a), (w // 2 - 14, y_a + 22), (w // 2 + 14, y_a + 22)], fill=(5, 150, 105, 240))
        draw.line([(w // 2, y_a + 22), (w // 2, y_a + 45)], fill=(5, 150, 105, 240), width=4)

    # Telemetry HUD
    draw.rectangle([30, 30, 320, 100], fill=(15, 23, 42, 220), outline=(5, 150, 105, 200), width=2)
    draw.text((45, 40), "NADIR DRONE TRACKING • CAM-02", fill=(167, 243, 208))
    draw.text((45, 60), "FLOW SPEED: 1.14 m/s (NOMINAL)", fill=(255, 255, 255))
    draw.text((45, 78), "DENSITY: 1.82 p/m² • STATUS: SAFE", fill=(16, 185, 129))

    enhancer = ImageEnhance.Contrast(img)
    return enhancer.enhance(1.2)


def create_arena_crowd_photo(w=1440, h=810) -> Image.Image:
    """Generate high-contrast arena bowl / grandstand crowd seating surveillance view."""
    np.random.seed(202)
    img_arr = np.full((h, w, 3), 40, dtype=np.uint8) # Dark stadium bowl backdrop
    img = Image.fromarray(img_arr)
    draw = ImageDraw.Draw(img, "RGBA")

    # Center illuminated field / stage area
    draw.polygon([(340, 200), (1100, 200), (1240, 680), (200, 680)], fill=(50, 140, 75, 255))
    # Field markings
    draw.rectangle([450, 280, 990, 600], outline=(255, 255, 255, 220), width=3)
    draw.ellipse([670, 390, 770, 490], outline=(255, 255, 255, 220), width=3)

    # Stadium seating tiers (curved rows packed with colorful crowd dots)
    tier_radii = list(range(720, 1150, 28))
    for r in tier_radii:
        draw.arc([w // 2 - r, -100 - (r - 720) // 2, w // 2 + r, 800 + r], start=195, end=345, fill=(100, 116, 139, 140), width=18)
        # Populate spectators in this tier row
        for angle_deg in np.linspace(200, 340, 140):
            ang = math.radians(angle_deg)
            cx = w // 2 + (r - 5) * math.cos(ang)
            cy = 350 + (r - 5) * math.sin(ang) * 0.75
            if 0 <= cx < w and 0 <= cy < h:
                c = [(248, 250, 252, 255), (239, 68, 68, 240), (16, 185, 129, 240), (245, 158, 11, 240), (59, 130, 246, 240)][np.random.randint(0, 5)]
                draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=c)

    # Safety Zone Bounding Boxes
    draw.rectangle([220, 240, 500, 640], outline=(16, 185, 129, 240), width=3)
    draw.text((230, 250), "SECTOR WEST • 92% CAP", fill=(167, 243, 208))

    draw.rectangle([940, 240, 1220, 640], outline=(245, 158, 11, 240), width=3)
    draw.text((950, 250), "SECTOR EAST • 98% CAP", fill=(253, 230, 138))

    # Floodlight ambient beam
    draw.polygon([(0, 0), (500, 400), (0, 700)], fill=(255, 255, 255, 18))
    draw.polygon([(w, 0), (w - 500, 400), (w, 700)], fill=(255, 255, 255, 18))

    enhancer = ImageEnhance.Contrast(img)
    return enhancer.enhance(1.22)


def create_transit_crowd_photo(w=1440, h=810) -> Image.Image:
    """Generate transit hub / entry choke-point pedestrian corridor view."""
    np.random.seed(303)
    img_arr = np.full((h, w, 3), 220, dtype=np.uint8)
    img = Image.fromarray(img_arr)
    draw = ImageDraw.Draw(img, "RGBA")

    # Turnstile / security barrier line across the middle
    draw.rectangle([0, 360, w, 410], fill=(71, 85, 105, 255))
    # Turnstile gating bays
    for bx in range(80, w, 110):
        draw.rectangle([bx, 340, bx + 45, 430], fill=(30, 41, 59, 255), outline=(16, 185, 129, 240), width=2)
        draw.line([(bx + 22, 360), (bx + 22, 410)], fill=(16, 185, 129, 255), width=3)

    # Ingress crowd funnelling into turnstiles from bottom
    def place_choke_crowd(cx, cy, count, rx, ry):
        xs = np.random.normal(cx, rx, count)
        ys = np.random.normal(cy, ry, count)
        valid = (xs >= 20) & (xs < w - 20) & (ys >= 420) & (ys < h - 20)
        xs, ys = xs[valid], ys[valid]
        for px, py in zip(xs, ys):
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(15, 23, 42, 240))
            if py > 520:
                draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 41, 59, 240))

    # Dense compression near turnstiles
    place_choke_crowd(w // 2, 490, 3200, 380, 70)
    # Egress free-flow emerging out top
    for ex in range(120, w - 100, 90):
        draw.line([(ex, 340), (ex + np.random.uniform(-10, 10), 100)], fill=(5, 150, 105, 160), width=3)

    # Warning alert zone on compressed entry funnel
    draw.polygon([(160, 430), (w - 160, 430), (w - 100, 620), (100, 620)], outline=(245, 158, 11, 250), width=4)
    draw.text((w // 2 - 120, 520), "CHOKE POINT FUNNEL • 2.65 p/m²", fill=(217, 119, 6))

    enhancer = ImageEnhance.Contrast(img)
    return enhancer.enhance(1.18)


if __name__ == "__main__":
    assets_dirs = [
        Path("dashboard/assets"),
        Path("sentinel/dashboard/assets"),
    ]
    for d in assets_dirs:
        d.mkdir(parents=True, exist_ok=True)

    print("Generating 4 high-contrast crowd-safety photographs...")
    photos = {
        "crowd_overview.jpg": create_overview_crowd_photo(),
        "crowd_drone.jpg": create_drone_nadir_photo(),
        "crowd_arena.jpg": create_arena_crowd_photo(),
        "crowd_transit.jpg": create_transit_crowd_photo(),
    }

    for name, img in photos.items():
        for d in assets_dirs:
            target_path = d / name
            img.save(str(target_path), "JPEG", quality=92, optimize=True)
            print(f"  ✓ Saved {target_path} ({target_path.stat().st_size // 1024} KB)")

    print("All 4 crowd-safety photographs generated successfully!")
