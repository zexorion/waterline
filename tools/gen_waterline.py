"""Generate pure-CSS Waterline underwater composer variants (waterline.css & shark.css).

Outputs:
  - src/variants/waterline.css  (Calm underwater composer: choppy 3D waves, sunbeams, organic caustics, looping minnows)
  - src/variants/shark.css      (Same underwater composer + 2.5-minute Great White Shark pass & minnow scatter)

Run:
  python3 tools/gen_waterline.py && python3 tools/build.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VARIANTS_DIR = ROOT / "src" / "variants"


def svg_data_uri(svg: str) -> str:
    """Compact & minimally encode an SVG string for CSS url("data:image/svg+xml,...").

    Uses single quotes inside SVG so double-quoted CSS url("...") stays safe
    with tools/build.py's CSS minifier while keeping data URIs lean.
    """
    compact = " ".join(svg.replace('"', "'").split()).replace("> <", "><")
    # Minimal safe URL encoding for CSS double-quoted data URI
    encoded = (
        compact.replace("%", "%25")
        .replace("#", "%23")
        .replace("<", "%3C")
        .replace(">", "%3E")
        .replace(" ", "%20")
    )
    return f'url("data:image/svg+xml,{encoded}")'


# =============================================================================
# SUMMER v3 — ORGANIC CAUSTICS, CHOPPY 3D WAVES & GREAT WHITE SHARK SEQUENCE
# =============================================================================
# Shared horizontal coordinate space: 0..760 maps 1:1 to composer width across:
#   - Sunbeams (::after)
#   - Choppy 3D raised water surface + emergent shark dorsal fin & wake (::before)
#   - Non-geometric organic tapered caustics + Snell underwater shafts (main-surface bg 1)
#   - 4 multi-preset looping/fleeing minnows + submerged Great White Shark (main-surface bg 2)
#
# Master synchronized sequence (dur = 150s = 2m 30s):
#   0.0s .. 123.0s : Calm aquarium — 4 silver minnows cruise 2 multi-preset 3D circuits
# 123.0s .. 127.0s : Panic! Minnows sense the predator from the left & dart off right
# 126.5s .. 140.5s : Great White Shark cruises L->R, dorsal fin slicing above the waves
# 140.5s .. 143.5s : Quiet empty tank
# 143.5s .. 150.0s : Minnows cautiously swim back in from the left & regroup seamlessly

MASTER_CYCLE_SEC = 150.0

# Real anatomically accurate Great White Shark (Carcharodon carcharias) silhouette
# Derived from PhyloPic CC0 Public Domain vector (uuid 545d45f0-0dd1-4cfd-aad6-2b835223ea0d),
# oriented right-facing in local 132 x 56.4 coordinates:
#   Dorsal fin tip: (72.0, 0.0) | Nose: (131.6, 25.0) | Tail tip: (0.3, 9.5) | Waterline: y = 14.8
SHARK_CC0_PATH = (
    "M73.1,0.3C75.2,1.1,77.1,2.3,78.9,4.1C80.5,5.7,81.7,7.2,84.6,11.3C85.5,12.5,86.2,13.6,86.3,13.7"
    "C86.5,13.9,87.9,14.0,97.8,14.9C106.3,15.6,111.1,16.2,115.4,17.1C118.2,17.7,119.1,18.0,123.2,19.7"
    "C124.5,20.3,126.2,21.0,126.9,21.2C130.7,22.6,131.7,23.4,131.6,25.0C131.5,26.0,131.1,26.5,129.1,27.6"
    "C127.3,28.6,126.1,29.0,125.2,29.0C125.0,29.0,124.8,29.1,124.3,29.6C123.0,30.9,121.2,31.9,118.0,32.8"
    "C117.4,33.0,115.5,33.5,113.8,33.9C112.1,34.3,109.7,34.9,108.5,35.2C106.1,35.9,104.4,36.3,100.2,37.1"
    "C98.6,37.4,97.2,37.7,97.1,37.7C96.6,37.9,94.4,40.6,91.3,45.0C88.2,49.5,86.7,51.3,84.9,53.2"
    "C83.8,54.3,82.7,55.2,81.6,56.0C81.1,56.3,80.9,56.4,80.7,56.3L80.4,56.3L80.7,54.9"
    "C80.9,54.1,81.4,51.8,81.9,49.8C82.4,47.8,83.0,45.5,83.2,44.6C83.6,43.1,84.4,39.4,84.4,39.2"
    "C84.4,39.1,84.2,39.1,83.6,39.1C83.2,39.1,82.2,39.0,81.3,39.0C76.5,38.7,72.1,38.1,67.1,37.1"
    "C65.0,36.7,58.0,34.9,57.0,34.6C56.3,34.4,55.7,34.0,55.5,33.7C55.4,33.5,55.3,33.4,55.2,33.5"
    "C54.5,33.7,54.1,33.8,51.7,33.7L49.3,33.7L49.0,33.3C48.0,32.0,46.4,31.5,41.7,31.2"
    "C40.6,31.1,39.3,31.0,38.8,31.0C38.0,30.8,36.8,30.5,36.6,30.4C36.5,30.4,36.3,30.4,36.0,30.5"
    "C35.2,30.9,34.5,31.0,33.6,31.0C32.6,31.0,32.6,31.0,32.4,30.3C32.4,30.1,32.3,29.8,32.3,29.8"
    "C32.2,29.7,31.7,29.6,30.7,29.6C29.0,29.5,28.4,29.5,25.2,29.0L23.2,28.7L23.0,28.9"
    "C22.5,29.2,22.0,29.9,21.3,31.2C20.2,33.1,20.0,33.5,18.4,34.7C17.1,35.7,16.6,36.2,16.0,37.6"
    "C15.3,38.9,14.9,39.5,14.1,40.3C12.3,42.1,10.1,43.0,7.2,43.2C6.1,43.2,6.1,43.2,6.1,43.0"
    "C6.1,42.8,6.2,42.6,6.9,41.7C7.7,40.7,7.8,40.4,7.9,39.5C8.0,38.6,8.1,38.3,8.6,37.8"
    "C9.0,37.4,9.1,37.2,9.3,36.4C10.1,33.9,10.7,31.3,11.0,29.3C11.2,27.7,11.2,25.7,10.9,24.8"
    "C10.3,22.7,8.9,20.4,6.8,17.7C6.2,16.9,5.4,16.0,5.2,15.6C4.5,14.5,3.6,14.0,2.9,14.1"
    "C2.8,14.1,2.7,14.1,2.6,13.5C2.5,12.7,2.2,12.1,1.4,11.2C1.1,10.7,0.6,10.2,0.5,9.9L0.3,9.5L0.7,9.4"
    "C1.3,9.4,2.4,9.4,3.3,9.6C4.7,9.9,6.1,10.6,8.5,12.1C9.2,12.5,10.4,13.2,11.3,13.7"
    "C15.1,15.8,17.0,17.5,20.2,21.6C21.7,23.6,21.9,23.8,22.3,24.2C23.2,24.9,24.5,24.9,26.7,24.3"
    "C32.4,22.9,33.7,22.5,34.3,22.4C35.1,22.3,35.3,22.2,35.5,21.8C35.6,21.6,35.6,21.4,35.6,21.0"
    "C35.5,20.7,35.6,20.4,35.6,20.2L35.7,19.9L36.3,20.0C36.8,20.0,37.3,20.1,38.0,20.4"
    "C39.7,21.0,39.7,21.0,41.4,20.6C47.1,19.0,52.9,18.0,65.6,16.2C68.5,15.9,70.8,15.5,70.8,15.5"
    "C70.8,15.5,70.7,15.4,70.6,15.3C70.4,15.2,70.1,15.2,69.4,15.2C68.5,15.2,68.5,15.2,68.5,15.0"
    "C68.5,14.6,68.8,14.2,69.4,13.9C70.1,13.4,70.2,13.2,70.8,12.0C71.7,10.2,72.1,8.5,72.2,6.7"
    "C72.3,5.5,72.2,5.0,71.7,3.3C71.3,2.0,71.2,1.0,71.4,0.3C71.5,0.0,71.6,0.0,71.9,0.0"
    "C72.1,0.0,72.6,0.1,73.1,0.3Z"
)

# Compact above-waterline portion of the exact same CC0 Great White silhouette:
# ONLY the tall curved dorsal fin (y=0..15.2) + tiny upper tail tip (y=9.5..15.2) —
# zero horizontal back bar, fading seamlessly into the water plane & V-wake!
SHARK_ABOVE_WATER_PATH = (
    "M73.1,0.3C75.2,1.1,77.1,2.3,78.9,4.1C80.5,5.7,81.7,7.2,84.6,11.3C85.5,12.5,86.2,13.6,86.8,14.8"
    "L68.4,14.8C68.8,14.4,69.1,14.1,69.4,13.9C70.1,13.4,70.2,13.2,70.8,12.0C71.7,10.2,72.1,8.5,72.2,6.7"
    "C72.3,5.5,72.2,5.0,71.7,3.3C71.3,2.0,71.2,1.0,71.4,0.3C71.5,0.0,71.6,0.0,71.9,0.0"
    "C72.1,0.0,72.6,0.1,73.1,0.3Z"
    "M0.3,9.5L0.7,9.4C1.3,9.4,2.4,9.4,3.3,9.6C4.7,9.9,6.1,10.6,8.5,12.1C9.2,12.5,10.4,13.2,11.3,13.7"
    "C12.2,14.2,12.8,14.5,13.4,14.8L4.8,14.8C4.1,14.2,3.4,14.0,2.9,14.1"
    "C2.8,14.1,2.7,14.1,2.6,13.5C2.5,12.7,2.2,12.1,1.4,11.2C1.1,10.7,0.6,10.2,0.5,9.9Z"
)


def _fmt_kt(v: float) -> str:
    """Compact SMIL keyTime formatter (0..1, max 3 decimals, strips leading/trailing zeros)."""
    if v <= 0.0:
        return "0"
    if v >= 1.0:
        return "1"
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    if s.startswith("0."):
        s = s[1:]
    return s if s else "0"


def _fmt_n(v: float, dec: int = 1) -> str:
    """Compact SVG number formatter stripping unnecessary trailing .0 and leading 0."""
    s = f"{v:.{dec}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s == "-0":
        return "0"
    if s.startswith("0."):
        return s[1:]
    if s.startswith("-0."):
        return "-" + s[2:]
    return s


def _shark_motion_keyframes(y_origin: float) -> tuple[str, str, str, str, str]:
    """Return synchronized SMIL keyframes for the Great White Shark pass (t=126.5s..140.5s).

    Shared identically by BOTH wave_uri (dorsal fin + V-wake) and fish_uri (submerged body)
    so the fin and body stay 100.00% locked across the waterline!
    """
    T = MASTER_CYCLE_SEC
    t_start = 126.5
    t_end = 140.5
    n_steps = 12

    key_times = ["0", _fmt_kt((t_start - 0.15) / T)]
    trans_vals = [f"-160,{y_origin:.1f}", f"-150,{y_origin:.1f}"]
    rot_vals = ["0 74 15", "0 74 15"]
    op_vals = ["0", "0"]

    for i in range(n_steps + 1):
        frac = i / n_steps
        t_cur = t_start + (t_end - t_start) * frac
        x = -142.0 + (905.0 - (-142.0)) * frac
        heave = 1.45 * math.sin(2.0 * math.pi * 3.5 * frac)
        pitch = 1.25 * math.cos(2.0 * math.pi * 3.5 * frac)
        op = 1.0
        if frac < 0.06:
            op = frac / 0.06
        elif frac > 0.94:
            op = (1.0 - frac) / 0.06
        key_times.append(_fmt_kt(t_cur / T))
        trans_vals.append(f"{x:.0f},{y_origin + heave:.1f}")
        rot_vals.append(f"{pitch:.1f} 74 15")
        op_vals.append(f"{op:.2f}")

    key_times.extend([_fmt_kt((t_end + 0.15) / T), "1"])
    trans_vals.extend([f"915,{y_origin:.1f}", f"-160,{y_origin:.1f}"])
    rot_vals.extend(["0 74 15", "0 74 15"])
    op_vals.extend(["0", "0"])

    return (
        ";".join(key_times),
        ";".join(trans_vals),
        ";".join(rot_vals),
        ";".join(op_vals),
        f"-160,{y_origin:.1f}",
    )


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def build_summer_rays_svg() -> str:
    """Distinct, separated volumetric golden sunbeams angling down-left onto the water."""
    return """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 760 220' preserveAspectRatio='none'>
  <defs>
    <filter id='rbWide' x='-35%' y='-20%' width='170%' height='145%'>
      <feGaussianBlur stdDeviation='15.5'/>
    </filter>
    <filter id='rbMid' x='-30%' y='-20%' width='160%' height='145%'>
      <feGaussianBlur stdDeviation='11.5'/>
    </filter>
    <filter id='rbCore' x='-30%' y='-20%' width='160%' height='145%'>
      <feGaussianBlur stdDeviation='7.5'/>
    </filter>
    <filter id='rbBloom' x='-30%' y='-80%' width='160%' height='260%'>
      <feGaussianBlur stdDeviation='10'/>
    </filter>

    <linearGradient id='rayWhisper' x1='0' y1='42' x2='0' y2='214' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#d9a864' stop-opacity='0'/>
      <stop offset='34%' stop-color='#e6b772' stop-opacity='0.06'/>
      <stop offset='74%' stop-color='#f3cd8e' stop-opacity='0.18'/>
      <stop offset='94%' stop-color='#ffe6b5' stop-opacity='0.26'/>
      <stop offset='100%' stop-color='#fff2cc' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='rayLeft' x1='0' y1='22' x2='0' y2='216' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#dba962' stop-opacity='0'/>
      <stop offset='24%' stop-color='#e7b870' stop-opacity='0.07'/>
      <stop offset='62%' stop-color='#f4cc8a' stop-opacity='0.25'/>
      <stop offset='91%' stop-color='#ffe9ba' stop-opacity='0.44'/>
      <stop offset='98%' stop-color='#fff5d6' stop-opacity='0.16'/>
      <stop offset='100%' stop-color='#fff5d6' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='rayHeroOuter' x1='0' y1='6' x2='0' y2='216' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#d8a35a' stop-opacity='0'/>
      <stop offset='18%' stop-color='#e5b268' stop-opacity='0.09'/>
      <stop offset='54%' stop-color='#f4c982' stop-opacity='0.28'/>
      <stop offset='88%' stop-color='#ffe7b0' stop-opacity='0.52'/>
      <stop offset='97%' stop-color='#fff4d2' stop-opacity='0.24'/>
      <stop offset='100%' stop-color='#fff4d2' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='rayHeroCore' x1='0' y1='22' x2='0' y2='216' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#f2ca84' stop-opacity='0'/>
      <stop offset='28%' stop-color='#f7d598' stop-opacity='0.08'/>
      <stop offset='66%' stop-color='#fce2ad' stop-opacity='0.28'/>
      <stop offset='92%' stop-color='#fff5d4' stop-opacity='0.56'/>
      <stop offset='100%' stop-color='#fff8e0' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='rayRight' x1='0' y1='26' x2='0' y2='216' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#d6a25c' stop-opacity='0'/>
      <stop offset='28%' stop-color='#e4b46c' stop-opacity='0.07'/>
      <stop offset='64%' stop-color='#f2c884' stop-opacity='0.23'/>
      <stop offset='91%' stop-color='#ffe6b4' stop-opacity='0.40'/>
      <stop offset='100%' stop-color='#fff3cf' stop-opacity='0'/>
    </linearGradient>

    <radialGradient id='hitHero' cx='50%' cy='55%' r='50%'>
      <stop offset='0%' stop-color='#fff7d6' stop-opacity='0.66'/>
      <stop offset='40%' stop-color='#f5cc82' stop-opacity='0.30'/>
      <stop offset='100%' stop-color='#e3b264' stop-opacity='0'/>
    </radialGradient>

    <radialGradient id='hitSide' cx='50%' cy='55%' r='50%'>
      <stop offset='0%' stop-color='#ffefc2' stop-opacity='0.42'/>
      <stop offset='48%' stop-color='#eab96e' stop-opacity='0.16'/>
      <stop offset='100%' stop-color='#d8a35a' stop-opacity='0'/>
    </radialGradient>
  </defs>

  <g filter='url(#rbWide)' opacity='0.56'>
    <animate attributeName='opacity' values='0.32;0.70;0.40;0.64;0.32' dur='11.6s' repeatCount='indefinite'/>
    <animateTransform attributeName='transform' type='translate' values='-3,0;3,0;-3,0' dur='11.6s' repeatCount='indefinite'/>
    <polygon points='438,46 462,46 348,212 316,212' fill='url(#rayWhisper)'/>
  </g>

  <g filter='url(#rbMid)' opacity='0.82'>
    <animate attributeName='opacity' values='0.64;0.94;0.70;0.88;0.64' dur='9.4s' repeatCount='indefinite'/>
    <animateTransform attributeName='transform' type='translate' values='0,0;3.5,0;-2.5,0;0,0' dur='9.4s' repeatCount='indefinite'/>
    <polygon points='496,20 536,20 416,214 368,214' fill='url(#rayLeft)'/>
  </g>

  <g opacity='0.92'>
    <animate attributeName='opacity' values='0.78;1;0.84;0.96;0.78' dur='8.4s' repeatCount='indefinite'/>
    <animateTransform attributeName='transform' type='translate' values='0,0;-3,0;3,0;0,0' dur='8.4s' repeatCount='indefinite'/>
    <g filter='url(#rbWide)'>
      <polygon points='588,6 648,6 528,215 456,215' fill='url(#rayHeroOuter)'/>
    </g>
    <g filter='url(#rbCore)'>
      <polygon points='604,22 634,22 512,214 474,214' fill='url(#rayHeroCore)'/>
    </g>
  </g>

  <g filter='url(#rbMid)' opacity='0.76'>
    <animate attributeName='opacity' values='0.58;0.88;0.56;0.80;0.58' dur='10.4s' repeatCount='indefinite'/>
    <animateTransform attributeName='transform' type='translate' values='2,0;-3,0;2,0' dur='10.4s' repeatCount='indefinite'/>
    <polygon points='678,26 720,26 608,214 556,214' fill='url(#rayRight)'/>
  </g>

  <g filter='url(#rbBloom)'>
    <ellipse cx='392' cy='211' rx='50' ry='12' fill='url(#hitSide)' opacity='0.74'>
      <animate attributeName='opacity' values='0.56;0.86;0.62;0.80;0.56' dur='9.4s' repeatCount='indefinite'/>
    </ellipse>
    <ellipse cx='492' cy='211' rx='76' ry='15' fill='url(#hitHero)' opacity='0.94'>
      <animate attributeName='opacity' values='0.78;1;0.82;0.96;0.78' dur='8.4s' repeatCount='indefinite'/>
      <animate attributeName='rx' values='70;82;73;79;70' dur='8.4s' repeatCount='indefinite'/>
    </ellipse>
    <ellipse cx='580' cy='211' rx='50' ry='11' fill='url(#hitSide)' opacity='0.68'>
      <animate attributeName='opacity' values='0.52;0.82;0.50;0.74;0.52' dur='10.4s' repeatCount='indefinite'/>
    </ellipse>
  </g>
</svg>"""


def _catmull_cubic(pts: list[tuple[float, float]]) -> str:
    """Convert (x, y) points into a compact, zero-space Catmull-Rom cubic path."""
    cmds = [f"M{pts[0][0]:.0f},{_fmt_n(pts[0][1], 1)}"]
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        cmds.append(
            f"C{c1x:.0f},{_fmt_n(c1y, 1)},{c2x:.0f},{_fmt_n(c2y, 1)},{p2[0]:.0f},{_fmt_n(p2[1], 1)}"
        )
    return "".join(cmds)


def _surface_row_pts(
    z_t: float,
    amps: list[tuple[float, float, float]],
    y_shift: float = 0.0,
    steps: int = 15,
) -> list[tuple[float, float]]:
    """Sample a 3D perspective choppy water surface curve inside viewBox 760 x 56.

    Coordinate mapping (::before has top: -28px, height: 56px):
      - y = 0..14.8 : open air above waves (room for shark dorsal fin slicing ~10px high!)
      - y = 15.2    : raised choppy back water horizon (~13px above composer border)
      - y = 28.4    : choppy front meniscus right on composer top border (y_composer = 0)
      - y = 28.4..56: rounded 16px corner wrap & underwater transition skirt
    """
    W = 760.0
    inset = 42.0 * ((1.0 - z_t) ** 1.30)
    x0 = 1.0 + inset
    x1 = W - 1.0 - inset
    span = x1 - x0

    y_plane = 15.2 + 13.2 * z_t + y_shift

    ts = [0.0, 0.011, 0.028, 0.056]
    mid_n = max(4, steps - 8)
    for k in range(1, mid_n):
        ts.append(0.056 + 0.888 * (k / mid_n))
    ts.extend([0.944, 0.972, 0.989, 1.0])

    pts: list[tuple[float, float]] = []
    for t in ts:
        x = x0 + span * t
        d_edge = min(x - x0, x1 - x)

        r_front = 17.0
        if d_edge < r_front:
            dx = r_front - d_edge
            front_drop = min(12.2, r_front - math.sqrt(max(0.0, r_front * r_front - dx * dx)))
        else:
            front_drop = 0.0

        corner_drop = front_drop * (z_t ** 1.40)
        wave_env = _smoothstep(16.0, 68.0, d_edge)
        dy = sum(a * math.sin(2.0 * math.pi * f * t + ph) for a, f, ph in amps) * wave_env

        pts.append((x, y_plane + dy + corner_drop))
    return pts


def _slab_silhouette_d(back_pts: list[tuple[float, float]], y_bot: float = 55.0) -> str:
    """Closed C1-smooth 3D rounded water-top silhouette wrapping over the composer's corners."""
    b0 = back_pts[0]
    b1 = back_pts[-1]
    left_shoulder = f"M0.8,{y_bot:.0f}L0.8,43C0.8,29,14,{b0[1]:.1f},{b0[0]:.0f},{b0[1]:.1f}"
    back_curve = _catmull_cubic(back_pts)
    back_rest = back_curve[back_curve.index("C") :]
    right_shoulder = f"C746,{b1[1]:.1f},759.2,29,759.2,43L759.2,{y_bot:.0f}Z"
    return left_shoulder + back_rest + right_shoulder


def _back_rim_full_d(back_pts: list[tuple[float, float]]) -> str:
    """Back horizon rim extending smoothly down both curved 3D perspective shoulders."""
    b0 = back_pts[0]
    b1 = back_pts[-1]
    left_arc = f"M2,38C3.5,26.5,16,{b0[1]:.1f},{b0[0]:.0f},{b0[1]:.1f}"
    back_curve = _catmull_cubic(back_pts)
    back_rest = back_curve[back_curve.index("C") :]
    right_arc = f"C744,{b1[1]:.1f},756.5,26.5,758,38"
    return left_arc + back_rest + right_arc


def _under_meniscus_d(front_pts: list[tuple[float, float]], y_bot: float = 55.0) -> str:
    """Water fill hanging immediately underneath the front meniscus lip down into the tank."""
    curve = _catmull_cubic(front_pts)
    return f"{curve}L759.2,44L759.2,{y_bot:.0f}L0.8,{y_bot:.0f}L0.8,44Z"


def build_summer_wave_svg(include_shark: bool = True) -> str:
    """Lively, choppy 3D rounded water surface + optional emergent Great White dorsal fin & V-wake."""
    phases4 = [2.0 * math.pi * k / 4 for k in range(4)]

    def cyclic(frames: list[str]) -> str:
        return ";".join(frames + [frames[0]])

    # Choppier, livelier multi-harmonic ocean swell on back horizon & front meniscus!
    back_pts_list = [
        _surface_row_pts(
            0.0,
            [(2.05, 2.7, -ph + 0.3), (0.98, 5.2, ph * 2.0 + 1.0), (0.42, 8.0, -ph * 2.0 + 0.6)],
            steps=12,
        )
        for ph in phases4
    ]
    slab_frames = [_slab_silhouette_d(pts, 55.0) for pts in back_pts_list]
    back_rim_frames = [_back_rim_full_d(pts) for pts in back_pts_list]

    front_pts_list = [
        _surface_row_pts(
            1.0,
            [(2.30, 3.1, -ph + 0.9), (1.08, 6.0, ph * 2.0 - 0.5), (0.44, 9.2, -ph * 2.0 + 1.3)],
            steps=14,
        )
        for ph in phases4
    ]
    front_rim_frames = [_catmull_cubic(pts) for pts in front_pts_list]
    front_fill_frames = [_under_meniscus_d(pts, 55.0) for pts in front_pts_list]
    sub_dark_frames = [
        _catmull_cubic(
            _surface_row_pts(
                1.0,
                [(2.30, 3.1, -ph + 0.9), (1.08, 6.0, ph * 2.0 - 0.5), (0.44, 9.2, -ph * 2.0 + 1.3)],
                y_shift=1.9,
                steps=12,
            )
        )
        for ph in phases4
    ]
    sub_bounce_frames = [
        _catmull_cubic(
            _surface_row_pts(
                1.0,
                [(1.95, 3.1, -ph + 0.9), (0.86, 6.0, ph * 2.0 - 0.5)],
                y_shift=3.4,
                steps=11,
            )
        )
        for ph in phases4
    ]

    # 4 choppy perspective ripple strata split into back-of-fin (2) & front-of-fin (2)
    strata_back_specs = [
        (0.20, 1.80, 2.9, 0.88, 5.6, 5.0, 0.95, 0.44, "sStrata"),
        (0.42, 2.00, 3.4, 0.98, 6.4, 4.2, 1.08, 0.58, "sStrataHot"),
    ]
    strata_front_specs = [
        (0.66, 2.15, 3.4, 1.05, 6.2, 4.5, 1.18, 0.70, "sStrataHot"),
        (0.86, 2.25, 3.1, 1.00, 5.8, 3.5, 1.20, 0.78, "sStrataHot"),
    ]

    def build_strata(specs, idx_offset):
        els = []
        for idx, (z_t, a1, f1, a2, f2, dur, sw, op, gid) in enumerate(specs, start=idx_offset):
            frames = [
                _catmull_cubic(
                    _surface_row_pts(
                        z_t,
                        [(a1, f1, -ph + idx * 1.15), (a2, f2, ph + idx * 0.7)],
                        steps=11,
                    )
                )
                for ph in phases4
            ]
            els.append(
                f"<path d='{frames[0]}' fill='none' stroke='url(#{gid})' stroke-width='{sw:.2f}' opacity='{op:.2f}'>"
                f"<animate attributeName='d' values='{cyclic(frames)}' dur='{dur:.1f}s' repeatCount='indefinite'/>"
                f"</path>"
            )
        return "".join(els)

    strata_back_svg = build_strata(strata_back_specs, 0)
    strata_front_svg = build_strata(strata_front_specs, 2)

    shark_defs = ""
    shark_fin_svg = ""
    if include_shark:
        sh_kt, sh_tr, sh_rt, sh_op, sh_init = _shark_motion_keyframes(y_origin=7.7)
        shark_defs = f"""
    <linearGradient id='finWetG' x1='0' y1='0' x2='0' y2='15' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#547e8e' stop-opacity='0.96'/>
      <stop offset='54%' stop-color='#2a4754' stop-opacity='0.94'/>
      <stop offset='86%' stop-color='#19303a' stop-opacity='0.72'/>
      <stop offset='100%' stop-color='#19303a' stop-opacity='0'/>
    </linearGradient>
    <linearGradient id='wakeGrad' x1='22' y1='0' x2='89' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#bfeef7' stop-opacity='0'/>
      <stop offset='48%' stop-color='#c8f1f9' stop-opacity='0.32'/>
      <stop offset='88%' stop-color='#ecfbfe' stop-opacity='0.78'/>
      <stop offset='100%' stop-color='#fff6d8' stop-opacity='0'/>
    </linearGradient>
    <clipPath id='finShapeClip'>
      <path d='{SHARK_ABOVE_WATER_PATH}'/>
    </clipPath>
    <filter id='wakeSoft' x='-15%' y='-120%' width='130%' height='340%'>
      <feGaussianBlur stdDeviation='1.5'/>
    </filter>
    <linearGradient id='finEdgeG' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#fff' stop-opacity='0'/>
      <stop offset='5%' stop-color='#fff' stop-opacity='1'/>
      <stop offset='95%' stop-color='#fff' stop-opacity='1'/>
      <stop offset='100%' stop-color='#fff' stop-opacity='0'/>
    </linearGradient>
    <mask id='finEdgeMask'>
      <rect x='0' y='0' width='760' height='27.5' fill='url(#finEdgeG)'/>
    </mask>"""
        shark_fin_svg = f"""
  <g mask='url(#finEdgeMask)'>
    <g transform='translate({sh_init})' opacity='0'>
      <animateTransform attributeName='transform' type='translate' keyTimes='{sh_kt}' values='{sh_tr}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>
      <animate attributeName='opacity' keyTimes='{sh_kt}' values='{sh_op}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>
      <g transform='rotate(0 74 15)'>
        <animateTransform attributeName='transform' type='rotate' keyTimes='{sh_kt}' values='{sh_rt}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>
        <path d='{SHARK_ABOVE_WATER_PATH}' fill='url(#finWetG)'/>
        <g clip-path='url(#finShapeClip)'>
          <path d='M73.5,0.4C76.2,1.6,79.5,4.8,85.2,13.0' fill='none' stroke='#c4eef7' stroke-width='1.2' opacity='0.65' stroke-linecap='round'/>
          <path d='M1.2,9.8C4.5,10.5,8.2,12.2,12.0,14.5' fill='none' stroke='#a8e0ec' stroke-width='0.9' opacity='0.45' stroke-linecap='round'/>
        </g>
        <g transform='translate(0,14.8)'>
          <path d='M86,0C72,-1.2,52,-2.4,24,-3.4M86,0C70,1.4,48,2.5,20,3.2' fill='none' stroke='url(#wakeGrad)' stroke-width='2.1' filter='url(#wakeSoft)'/>
          <path d='M87,0C75,-0.8,58,-1.6,38,-2.2M87,0C74,1.0,55,1.8,34,2.3' fill='none' stroke='url(#wakeGrad)' stroke-width='0.95' stroke-linecap='round'/>
          <ellipse cx='78' cy='0.3' rx='10' ry='1.5' fill='#dcf7fc' opacity='0.42' filter='url(#wakeSoft)'/>
        </g>
      </g>
    </g>
  </g>"""

    return f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 760 56' preserveAspectRatio='none'>
  <defs>
    <linearGradient id='slabVert' x1='0' y1='13' x2='0' y2='54' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#4e8c9c' stop-opacity='0.82'/>
      <stop offset='26%' stop-color='#3a7485' stop-opacity='0.76'/>
      <stop offset='42%' stop-color='#2b5e6e' stop-opacity='0.58'/>
      <stop offset='66%' stop-color='#193946' stop-opacity='0.26'/>
      <stop offset='100%' stop-color='#131d23' stop-opacity='0'/>
    </linearGradient>

    <radialGradient id='topSunPool' cx='50%' cy='58%' r='50%'>
      <stop offset='0%' stop-color='#fff8d8' stop-opacity='0.84'/>
      <stop offset='34%' stop-color='#f7d690' stop-opacity='0.48'/>
      <stop offset='68%' stop-color='#96cdd4' stop-opacity='0.14'/>
      <stop offset='100%' stop-color='#4a8899' stop-opacity='0'/>
    </radialGradient>

    <radialGradient id='topSunPoolL' cx='50%' cy='58%' r='50%'>
      <stop offset='0%' stop-color='#fff0c4' stop-opacity='0.46'/>
      <stop offset='54%' stop-color='#acd8dc' stop-opacity='0.14'/>
      <stop offset='100%' stop-color='#4a8899' stop-opacity='0'/>
    </radialGradient>

    <linearGradient id='frontSkirt' x1='0' y1='27' x2='0' y2='54' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#2e6474' stop-opacity='0.52'/>
      <stop offset='32%' stop-color='#1c4250' stop-opacity='0.28'/>
      <stop offset='74%' stop-color='#142730' stop-opacity='0.08'/>
      <stop offset='100%' stop-color='#13181c' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='frontRimG' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#89cedc' stop-opacity='0.20'/>
      <stop offset='2%' stop-color='#a4e4f0' stop-opacity='0.92'/>
      <stop offset='10%' stop-color='#8fd2e0' stop-opacity='0.68'/>
      <stop offset='34%' stop-color='#9edde9' stop-opacity='0.74'/>
      <stop offset='47%' stop-color='#d6efe8' stop-opacity='0.88'/>
      <stop offset='53%' stop-color='#fae6b8' stop-opacity='0.96'/>
      <stop offset='57%' stop-color='#d8eee8' stop-opacity='0.86'/>
      <stop offset='64%' stop-color='#fff9df' stop-opacity='1'/>
      <stop offset='70%' stop-color='#fde4ae' stop-opacity='0.96'/>
      <stop offset='77%' stop-color='#f0d9a6' stop-opacity='0.88'/>
      <stop offset='88%' stop-color='#94d6e4' stop-opacity='0.70'/>
      <stop offset='98%' stop-color='#a4e4f0' stop-opacity='0.92'/>
      <stop offset='100%' stop-color='#89cedc' stop-opacity='0.20'/>
    </linearGradient>

    <linearGradient id='backRimG' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#7bc0cf' stop-opacity='0'/>
      <stop offset='3%' stop-color='#8cccd9' stop-opacity='0.52'/>
      <stop offset='38%' stop-color='#86c5d4' stop-opacity='0.48'/>
      <stop offset='54%' stop-color='#eadfb8' stop-opacity='0.70'/>
      <stop offset='65%' stop-color='#fff2c6' stop-opacity='0.92'/>
      <stop offset='77%' stop-color='#dfd1aa' stop-opacity='0.68'/>
      <stop offset='97%' stop-color='#8cccd9' stop-opacity='0.52'/>
      <stop offset='100%' stop-color='#7bc0cf' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='sStrata' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#82c4d4' stop-opacity='0'/>
      <stop offset='8%' stop-color='#8accd9' stop-opacity='0.36'/>
      <stop offset='46%' stop-color='#a4dce6' stop-opacity='0.48'/>
      <stop offset='64%' stop-color='#fff1c4' stop-opacity='0.88'/>
      <stop offset='78%' stop-color='#cde0d8' stop-opacity='0.52'/>
      <stop offset='92%' stop-color='#8accd9' stop-opacity='0.36'/>
      <stop offset='100%' stop-color='#82c4d4' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='sStrataHot' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#88cad8' stop-opacity='0'/>
      <stop offset='6%' stop-color='#90d2e0' stop-opacity='0.44'/>
      <stop offset='42%' stop-color='#a8dfe8' stop-opacity='0.54'/>
      <stop offset='52%' stop-color='#f6e3b6' stop-opacity='0.84'/>
      <stop offset='64%' stop-color='#fff8d6' stop-opacity='0.98'/>
      <stop offset='74%' stop-color='#f3d89c' stop-opacity='0.82'/>
      <stop offset='94%' stop-color='#90d2e0' stop-opacity='0.44'/>
      <stop offset='100%' stop-color='#88cad8' stop-opacity='0'/>
    </linearGradient>

    <linearGradient id='bounceG' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#84c8d8' stop-opacity='0'/>
      <stop offset='4%' stop-color='#96d8e6' stop-opacity='0.48'/>
      <stop offset='45%' stop-color='#9cdce8' stop-opacity='0.34'/>
      <stop offset='64%' stop-color='#ffeec0' stop-opacity='0.66'/>
      <stop offset='96%' stop-color='#96d8e6' stop-opacity='0.48'/>
      <stop offset='100%' stop-color='#84c8d8' stop-opacity='0'/>
    </linearGradient>

    <filter id='rimBloom' x='-4%' y='-60%' width='108%' height='220%'>
      <feGaussianBlur in='SourceGraphic' stdDeviation='2.4' result='g'/>
      <feMerge>
        <feMergeNode in='g'/>
        <feMergeNode in='SourceGraphic'/>
      </feMerge>
    </filter>
    <filter id='strataSoft' x='-2%' y='-40%' width='104%' height='180%'>
      <feGaussianBlur stdDeviation='0.5'/>
    </filter>

    <clipPath id='capClip'>
      <path d='M0.5,56L0.5,43C0.5,27.5,14,10,43,9.5L717,9.5C746,10,759.5,27.5,759.5,43L759.5,56Z'/>
    </clipPath>
    <clipPath id='innerClip'>
      <path d='M0.8,56L0.8,44.4A16,16,0,0,1,16.8,28.4L743.2,28.4A16,16,0,0,1,759.2,44.4L759.2,56Z'/>
    </clipPath>{shark_defs}
  </defs>

  <g clip-path='url(#capClip)'>
    <path d='{slab_frames[0]}' fill='url(#slabVert)'>
      <animate attributeName='d' values='{cyclic(slab_frames)}' dur='5.0s' repeatCount='indefinite'/>
    </path>

    <ellipse cx='490' cy='25.5' rx='158' ry='10' fill='url(#topSunPool)' opacity='0.94'>
      <animate attributeName='opacity' values='0.78;1;0.84;0.96;0.78' dur='8.4s' repeatCount='indefinite'/>
      <animate attributeName='rx' values='148;168;152;164;148' dur='8.4s' repeatCount='indefinite'/>
    </ellipse>
    <ellipse cx='394' cy='25.5' rx='78' ry='8.5' fill='url(#topSunPoolL)' opacity='0.78'>
      <animate attributeName='opacity' values='0.54;0.92;0.60;0.84;0.54' dur='9.4s' repeatCount='indefinite'/>
    </ellipse>
    <ellipse cx='582' cy='25.5' rx='74' ry='8' fill='url(#topSunPoolL)' opacity='0.72'>
      <animate attributeName='opacity' values='0.50;0.86;0.54;0.78;0.50' dur='10.4s' repeatCount='indefinite'/>
    </ellipse>

    <g fill='none' stroke='#b4e6ef' stroke-width='0.72'>
      <ellipse cx='220' cy='21.5' rx='22' ry='2.0' opacity='0.14'>
        <animate attributeName='rx' values='10;48;72' dur='6.8s' repeatCount='indefinite'/>
        <animate attributeName='ry' values='1.0;3.0;3.7' dur='6.8s' repeatCount='indefinite'/>
        <animate attributeName='opacity' values='0;0.28;0' dur='6.8s' repeatCount='indefinite'/>
      </ellipse>
      <ellipse cx='220' cy='21.5' rx='14' ry='1.4' opacity='0.10'>
        <animate attributeName='rx' values='6;36;58' dur='6.8s' begin='-2.2s' repeatCount='indefinite'/>
        <animate attributeName='ry' values='0.8;2.3;3.1' dur='6.8s' begin='-2.2s' repeatCount='indefinite'/>
        <animate attributeName='opacity' values='0;0.22;0' dur='6.8s' begin='-2.2s' repeatCount='indefinite'/>
      </ellipse>
      <ellipse cx='488' cy='22.2' rx='24' ry='2.1' stroke='#fff0c4' opacity='0.18'>
        <animate attributeName='rx' values='12;54;80' dur='8.4s' begin='-3.1s' repeatCount='indefinite'/>
        <animate attributeName='ry' values='1.1;3.2;3.9' dur='8.4s' begin='-3.1s' repeatCount='indefinite'/>
        <animate attributeName='opacity' values='0;0.34;0' dur='8.4s' begin='-3.1s' repeatCount='indefinite'/>
      </ellipse>
    </g>

    <g fill='none' stroke-linecap='round' filter='url(#strataSoft)'>
      {strata_back_svg}
    </g>

    <path d='{back_rim_frames[0]}' fill='none' stroke='url(#backRimG)' stroke-width='1.05' stroke-linecap='round'>
      <animate attributeName='d' values='{cyclic(back_rim_frames)}' dur='5.0s' repeatCount='indefinite'/>
    </path>
  </g>{shark_fin_svg}

  <g clip-path='url(#capClip)'>
    <g fill='none' stroke-linecap='round' filter='url(#strataSoft)'>
      {strata_front_svg}
    </g>

    <g clip-path='url(#innerClip)'>
      <path d='{front_fill_frames[0]}' fill='url(#frontSkirt)'>
        <animate attributeName='d' values='{cyclic(front_fill_frames)}' dur='3.8s' repeatCount='indefinite'/>
      </path>
    </g>

    <path d='{sub_dark_frames[0]}' fill='none' stroke='#07161e' stroke-width='2.7' opacity='0.64' stroke-linecap='round'>
      <animate attributeName='d' values='{cyclic(sub_dark_frames)}' dur='3.8s' repeatCount='indefinite'/>
    </path>
    <path d='{sub_bounce_frames[0]}' fill='none' stroke='url(#bounceG)' stroke-width='0.78' opacity='0.50' stroke-linecap='round'>
      <animate attributeName='d' values='{cyclic(sub_bounce_frames)}' dur='3.8s' repeatCount='indefinite'/>
    </path>
    <path d='{front_rim_frames[0]}' fill='none' stroke='url(#frontRimG)' stroke-width='1.55' stroke-linecap='round' filter='url(#rimBloom)'>
      <animate attributeName='d' values='{cyclic(front_rim_frames)}' dur='3.8s' repeatCount='indefinite'/>
    </path>
  </g>
</svg>"""


def _tapered_y_cusp_d(
    cx: float,
    cy: float,
    arms: list[tuple[float, float, float]],
    core_r: float,
) -> str:
    """Build ONE closed filled organic optical Y-cusp / broken curved caustic ribbon.

    Instead of uniform geometric wireframes, each feature has a swollen optical
    convergence crotch (`core_r`) whose curved sinuous arms taper smoothly to razor-thin
    gossamer tips that break off naturally into the dark water!
    """
    # Sort arms counterclockwise by angle so the closed perimeter never self-intersects
    sorted_arms = sorted(arms, key=lambda a: a[0])
    m = len(sorted_arms)
    if m == 2:
        # Organic curved S/C tapered light ribbon (2 opposing arms)
        (a0, l0, b0), (a1, l1, b1) = sorted_arms
        t0x, t0y = cx + math.cos(a0) * l0, cy + math.sin(a0) * l0
        t1x, t1y = cx + math.cos(a1) * l1, cy + math.sin(a1) * l1
        # Mid-points with curved bow + perpendicular thickness at center core
        m0x = (cx + t0x) * 0.5 - math.sin(a0) * b0
        m0y = (cy + t0y) * 0.5 + math.cos(a0) * b0
        m1x = (cx + t1x) * 0.5 - math.sin(a1) * b1
        m1y = (cy + t1y) * 0.5 + math.cos(a1) * b1
        # Tangent across core
        dx, dy = t1x - t0x, t1y - t0y
        dlen = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / dlen, dx / dlen
        c_ax, c_ay = cx + nx * core_r, cy + ny * core_r
        c_bx, c_by = cx - nx * core_r, cy - ny * core_r
        return (
            f"M{t0x:.0f},{t0y:.0f}"
            f"Q{m0x + nx * core_r * 0.45:.0f},{m0y + ny * core_r * 0.45:.0f},{c_ax:.0f},{c_ay:.0f}"
            f"Q{m1x + nx * core_r * 0.45:.0f},{m1y + ny * core_r * 0.45:.0f},{t1x:.0f},{t1y:.0f}"
            f"Q{m1x - nx * core_r * 0.45:.0f},{m1y - ny * core_r * 0.45:.0f},{c_bx:.0f},{c_by:.0f}"
            f"Q{m0x - nx * core_r * 0.45:.0f},{m0y - ny * core_r * 0.45:.0f},{t0x:.0f},{t0y:.0f}Z"
        )

    # 3-arm (or 4-arm) concave webbed optical Y-cusp!
    tips = [(cx + math.cos(a) * l, cy + math.sin(a) * l) for a, l, _ in sorted_arms]
    crotches = []
    for k in range(m):
        a_cur = sorted_arms[k][0]
        a_nxt = sorted_arms[(k + 1) % m][0]
        if a_nxt <= a_cur:
            a_nxt += 2.0 * math.pi
        a_mid = 0.5 * (a_cur + a_nxt)
        crotches.append((cx + math.cos(a_mid) * core_r, cy + math.sin(a_mid) * core_r))

    parts = [f"M{tips[0][0]:.0f},{tips[0][1]:.0f}"]
    for k in range(m):
        a_k, l_k, b_k = sorted_arms[k]
        tx_k, ty_k = tips[k]
        crx, cry = crotches[k]
        # Curve inward from tip k -> concave crotch k
        mx_in = (tx_k + crx) * 0.5 - math.sin(a_k) * b_k
        my_in = (ty_k + cry) * 0.5 + math.cos(a_k) * b_k
        parts.append(f"Q{mx_in:.0f},{my_in:.0f},{crx:.0f},{cry:.0f}")

        # Curve outward from concave crotch k -> tip k+1
        nxt = (k + 1) % m
        a_n, l_n, b_n = sorted_arms[nxt]
        tx_n, ty_n = tips[nxt]
        mx_out = (crx + tx_n) * 0.5 - math.sin(a_n) * b_n
        my_out = (cry + ty_n) * 0.5 + math.cos(a_n) * b_n
        parts.append(f"Q{mx_out:.0f},{my_out:.0f},{tx_n:.0f},{ty_n:.0f}")
    parts.append("Z")
    return "".join(parts)


def _build_organic_caustic_layer(
    seed: int,
    specs: list[tuple[float, float, int, float]],
    n_kf: int = 4,
) -> list[str]:
    """Generate `n_kf + 1` cyclic morphing frames for a layer of organic broken caustic wisps.

    Each item in `specs` is `(base_x, base_y, n_arms (2 or 3), scale)`.
    Every wisp independently drifts, curls its arms, extends/retracts tips, and shifts
    its core thickness — zero uniform grid, zero closed geometric polygons!
    """
    rng = random.Random(seed)
    features = []
    for bx, by, n_arms, sc in specs:
        # Slanted organic base angles following the refracted sun angle
        base_rot = rng.uniform(0.0, 2.0 * math.pi)
        arm_params = []
        for j in range(n_arms):
            if n_arms == 2:
                ang0 = (0.45 if j == 0 else math.pi + 0.45) + rng.uniform(-0.48, 0.48)
                length0 = rng.uniform(22.0, 42.0) * sc
            else:
                ang0 = base_rot + j * (2.0 * math.pi / 3.0) + rng.uniform(-0.38, 0.38)
                length0 = rng.uniform(17.0, 38.0) * sc
            bow0 = rng.uniform(-7.5, 7.5) * sc
            arm_params.append(
                (
                    ang0,
                    rng.uniform(-0.26, 0.26),   # angular sway
                    rng.uniform(0.0, 6.28),
                    length0,
                    rng.uniform(0.18, 0.36),    # length breathing fraction
                    rng.uniform(0.0, 6.28),
                    bow0,
                    rng.uniform(3.5, 8.0) * sc, # bow wave amp
                    rng.uniform(0.0, 6.28),
                )
            )
        features.append(
            (
                bx,
                by,
                rng.uniform(5.5, 11.5),        # drift rx
                rng.uniform(0.0, 6.28),
                rng.uniform(3.5, 7.5),         # drift ry
                rng.uniform(0.0, 6.28),
                rng.uniform(1.45, 2.35) * sc,  # delicate organic optical cusp core
                arm_params,
            )
        )

    frames: list[str] = []
    for k in range(n_kf):
        phi = 2.0 * math.pi * k / n_kf
        segs: list[str] = []
        for bx, by, drx, dpx, dry, dpy, core_r, arm_params in features:
            cx = bx + drx * math.cos(phi + dpx)
            cy = by + dry * math.sin(phi + dpy)
            arms_k = []
            for ang0, a_sw, a_ph, l0, l_br, l_ph, b0, b_sw, b_ph in arm_params:
                ang = ang0 + a_sw * math.sin(phi + a_ph)
                length = l0 * (1.0 + l_br * math.cos(phi + l_ph))
                bow = b0 + b_sw * math.sin(phi + b_ph)
                arms_k.append((ang, length, bow))
            r_k = core_r * (0.86 + 0.22 * math.sin(phi + dpx))
            segs.append(_tapered_y_cusp_d(cx, cy, arms_k, r_k))
        frames.append("".join(segs))
    frames.append(frames[0])
    return frames


def build_summer_caustics_svg() -> str:
    """Organic, non-geometric, smaller-scale dissolving caustic wisps + Snell refracted rays.

    Uses 3 coprime staggered layers of filled tapered Y-cusps & broken curling ribbons
    (smaller cell spacing ~65-90px, subtle ghostly contrast, zero geometric wireframes!)
    that continuously bend, wriggle, materialize, and dissolve in place.
    """
    # Smaller tighter organic clusters concentrated under the sunbeams (x=220..680) + subtle wisps left/right
    layer_a_specs = [
        (165, 22, 2, 0.80),
        (258, 30, 3, 0.88),
        (332, 18, 3, 0.92),
        (356, 62, 3, 0.86),
        (424, 24, 3, 0.96),
        (446, 56, 2, 0.90),
        (498, 16, 3, 1.00),
        (528, 48, 3, 0.94),
        (590, 26, 3, 0.90),
        (652, 34, 2, 0.82),
        (476, 80, 2, 0.82),
    ]
    layer_b_specs = [
        (214, 44, 2, 0.78),
        (296, 48, 3, 0.86),
        (382, 34, 3, 0.94),
        (398, 76, 2, 0.82),
        (462, 32, 3, 0.98),
        (506, 64, 3, 0.88),
        (554, 20, 3, 0.94),
        (572, 54, 2, 0.86),
        (626, 18, 3, 0.84),
        (694, 46, 2, 0.76),
    ]
    layer_c_sun_specs = [
        (368, 14, 2, 0.82),
        (418, 42, 3, 0.88),
        (468, 14, 3, 0.92),
        (492, 40, 3, 0.94),
        (536, 28, 2, 0.88),
        (566, 38, 3, 0.86),
        (440, 68, 2, 0.80),
    ]

    frames_a = _build_organic_caustic_layer(seed=41, specs=layer_a_specs, n_kf=4)
    frames_b = _build_organic_caustic_layer(seed=97, specs=layer_b_specs, n_kf=4)
    frames_c = _build_organic_caustic_layer(seed=151, specs=layer_c_sun_specs, n_kf=4)

    return f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 760 128' preserveAspectRatio='xMidYMin slice'>
  <defs>
    <!-- Soft painterly underwater optical caustic bloom (ghostly, never sharp!) -->
    <filter id='wispBloom' x='-12%' y='-18%' width='124%' height='136%'>
      <feGaussianBlur in='SourceGraphic' stdDeviation='3.8' result='g'/>
      <feGaussianBlur in='SourceGraphic' stdDeviation='1.25' result='c'/>
      <feMerge>
        <feMergeNode in='g'/>
        <feMergeNode in='c'/>
      </feMerge>
    </filter>
    <filter id='wispSoft' x='-12%' y='-18%' width='124%' height='136%'>
      <feGaussianBlur in='SourceGraphic' stdDeviation='2.8' result='g'/>
      <feGaussianBlur in='SourceGraphic' stdDeviation='1.05' result='c'/>
      <feMerge>
        <feMergeNode in='g'/>
        <feMergeNode in='c'/>
      </feMerge>
    </filter>
    <filter id='uwRayBlur' x='-25%' y='-15%' width='150%' height='130%'>
      <feGaussianBlur stdDeviation='11.5'/>
    </filter>

    <linearGradient id='wispGradA' x1='0' y1='0' x2='760' y2='0' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#5aa6ba'/>
      <stop offset='38%' stop-color='#7ac6d6'/>
      <stop offset='54%' stop-color='#c2e8e4'/>
      <stop offset='65%' stop-color='#fdf0c6'/>
      <stop offset='78%' stop-color='#a6dce6'/>
      <stop offset='100%' stop-color='#62aec0'/>
    </linearGradient>

    <linearGradient id='wispGradSun' x1='320' y1='0' x2='640' y2='86' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#9adce8'/>
      <stop offset='42%' stop-color='#fff1c4'/>
      <stop offset='78%' stop-color='#9ee0ec'/>
      <stop offset='100%' stop-color='#60aec0'/>
    </linearGradient>

    <linearGradient id='uwShaftHero' x1='0' y1='0' x2='0' y2='114' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#fff2c4' stop-opacity='0.34'/>
      <stop offset='26%' stop-color='#96dbe4' stop-opacity='0.20'/>
      <stop offset='64%' stop-color='#4892a6' stop-opacity='0.06'/>
      <stop offset='100%' stop-color='#1d3f4c' stop-opacity='0'/>
    </linearGradient>
    <linearGradient id='uwShaftSide' x1='0' y1='0' x2='0' y2='100' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#f6e0aa' stop-opacity='0.22'/>
      <stop offset='30%' stop-color='#78c4d4' stop-opacity='0.12'/>
      <stop offset='70%' stop-color='#356e80' stop-opacity='0.03'/>
      <stop offset='100%' stop-color='#1a3742' stop-opacity='0'/>
    </linearGradient>

    <!-- Nested masks: ocean depth attenuation x horizontal sunbeam spotlight -->
    <linearGradient id='vDepthG' x1='0' y1='0' x2='0' y2='116' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#fff' stop-opacity='0.94'/>
      <stop offset='26%' stop-color='#fff' stop-opacity='0.64'/>
      <stop offset='56%' stop-color='#fff' stop-opacity='0.26'/>
      <stop offset='82%' stop-color='#fff' stop-opacity='0.05'/>
      <stop offset='100%' stop-color='#fff' stop-opacity='0'/>
    </linearGradient>
    <mask id='maskDepth'>
      <rect width='760' height='128' fill='url(#vDepthG)'/>
    </mask>

    <radialGradient id='sunSpotG' cx='58%' cy='14%' r='52%' fx='63%' fy='0%'>
      <stop offset='0%' stop-color='#fff' stop-opacity='1'/>
      <stop offset='42%' stop-color='#fff' stop-opacity='0.74'/>
      <stop offset='76%' stop-color='#fff' stop-opacity='0.22'/>
      <stop offset='100%' stop-color='#fff' stop-opacity='0.04'/>
    </radialGradient>
    <mask id='maskSun'>
      <rect width='760' height='128' fill='url(#sunSpotG)'/>
    </mask>

    <radialGradient id='sunConeHot' cx='60%' cy='10%' r='36%' fx='64%' fy='0%'>
      <stop offset='0%' stop-color='#fff' stop-opacity='1'/>
      <stop offset='48%' stop-color='#fff' stop-opacity='0.50'/>
      <stop offset='84%' stop-color='#fff' stop-opacity='0.06'/>
      <stop offset='100%' stop-color='#fff' stop-opacity='0'/>
    </radialGradient>
    <mask id='maskHot'>
      <rect width='760' height='128' fill='url(#sunConeHot)'/>
    </mask>
  </defs>

  <!-- 1. Snell-refracted underwater sun shafts plunging from Shafts 1, 2, 3 -->
  <g filter='url(#uwRayBlur)'>
    <polygon points='368,0 416,0 370,100 322,100' fill='url(#uwShaftSide)' opacity='0.80'>
      <animate attributeName='opacity' values='0.58;0.94;0.64;0.86;0.58' dur='9.4s' repeatCount='indefinite'/>
      <animateTransform attributeName='transform' type='translate' values='0,0;5,0;-3,0;0,0' dur='9.4s' repeatCount='indefinite'/>
    </polygon>
    <polygon points='456,0 528,0 474,114 402,114' fill='url(#uwShaftHero)' opacity='0.94'>
      <animate attributeName='opacity' values='0.76;1;0.82;0.96;0.76' dur='8.4s' repeatCount='indefinite'/>
      <animateTransform attributeName='transform' type='translate' values='0,0;-4,0;5,0;0,0' dur='8.4s' repeatCount='indefinite'/>
    </polygon>
    <polygon points='556,0 608,0 562,98 510,98' fill='url(#uwShaftSide)' opacity='0.72'>
      <animate attributeName='opacity' values='0.52;0.86;0.50;0.76;0.52' dur='10.4s' repeatCount='indefinite'/>
      <animateTransform attributeName='transform' type='translate' values='3,0;-4,0;3,0' dur='10.4s' repeatCount='indefinite'/>
    </polygon>
  </g>

  <!-- 2. Three staggered, non-geometric, morphing & dissolving organic caustic wisp layers -->
  <g mask='url(#maskDepth)'>
    <g mask='url(#maskSun)'>
      <path d='{frames_a[0]}' fill='url(#wispGradA)' opacity='0.26' filter='url(#wispBloom)'>
        <animate attributeName='d' values='{";".join(frames_a)}' dur='7.4s' repeatCount='indefinite'/>
        <animate attributeName='opacity' values='0.16;0.34;0.14;0.30;0.16' dur='7.4s' repeatCount='indefinite'/>
      </path>
      <path d='{frames_b[0]}' fill='url(#wispGradA)' opacity='0.24' filter='url(#wispBloom)'>
        <animate attributeName='d' values='{";".join(frames_b)}' dur='10.6s' repeatCount='indefinite'/>
        <animate attributeName='opacity' values='0.32;0.12;0.30;0.16;0.32' dur='10.6s' repeatCount='indefinite'/>
      </path>
    </g>

    <!-- Warm golden-aqua sunlit wisps right beneath the 3 sunbeams -->
    <g mask='url(#maskHot)'>
      <path d='{frames_c[0]}' fill='url(#wispGradSun)' opacity='0.28' filter='url(#wispSoft)'>
        <animate attributeName='d' values='{";".join(frames_c)}' dur='8.8s' repeatCount='indefinite'/>
        <animate attributeName='opacity' values='0.18;0.38;0.20;0.34;0.18' dur='8.4s' repeatCount='indefinite'/>
      </path>
    </g>
  </g>
</svg>"""


def _eval_closed_catmull_3d(
    waypoints: list[tuple[float, float, float]], u: float
) -> tuple[float, float, float]:
    """Evaluate a closed uniform 3D Catmull-Rom spline at u in [0, 1)."""
    n = len(waypoints)
    s = (u % 1.0) * n
    i = int(math.floor(s)) % n
    t = s - math.floor(s)

    p0 = waypoints[(i - 1) % n]
    p1 = waypoints[i % n]
    p2 = waypoints[(i + 1) % n]
    p3 = waypoints[(i + 2) % n]

    t2 = t * t
    t3 = t2 * t
    out = []
    for k in range(3):
        val = 0.5 * (
            (2.0 * p1[k])
            + (-p0[k] + p2[k]) * t
            + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
            + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
        )
        out.append(val)
    return (out[0], out[1], out[2])


def _arc_length_lut(waypoints: list[tuple[float, float, float]], z_weight: float = 85.0, steps: int = 800) -> list[float]:
    """Build cumulative weighted 3D arc-length table for silky-constant cruise speed."""
    cum = [0.0]
    prev = _eval_closed_catmull_3d(waypoints, 0.0)
    for i in range(1, steps + 1):
        cur = _eval_closed_catmull_3d(waypoints, i / steps)
        ds = math.sqrt((cur[0] - prev[0]) ** 2 + (cur[1] - prev[1]) ** 2 + ((cur[2] - prev[2]) * z_weight) ** 2)
        cum.append(cum[-1] + ds)
        prev = cur
    total = cum[-1] or 1.0
    return [c / total for c in cum]


def _u_for_arc(lut: list[float], s_target: float) -> float:
    """Invert normalized arc-length fraction s_target in [0, 1) -> spline parameter u."""
    s = s_target % 1.0
    lo, hi = 0, len(lut) - 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if lut[mid] <= s:
            lo = mid
        else:
            hi = mid
    span = lut[hi] - lut[lo]
    frac = (s - lut[lo]) / span if span > 1e-9 else 0.0
    return (lo + frac) / (len(lut) - 1)


def _compile_choreographed_fish_track(
    waypoints: list[tuple[float, float, float]],
    n_calm_loops: int,
    n_calm_samples: int,
    base_scale: float,
    phase_offset: float,
    dx_off: float,
    dy_off: float,
    bob_amp: float,
    bob_cycles: int,
    base_opacity: float,
    panic_delay: float,
    return_delay: float,
    flee_y_bias: float,
) -> tuple[str, str, str, str, str, tuple[str, str, str, str]]:
    """Compile a full 150s choreographed minnow track with keyTimes:
      1) 0..123s   : Calm multi-preset 3D aquarium loops (smooth 3D yaw banking turns!)
      2) 123..127s : PANIC! Rapidly turns right & darts off the right edge before the shark
      3) 127..143s : Hidden off-screen while the Great White Shark cruises through
      4) 143..150s : Cautiously swims back in from the LEFT edge and smoothly rejoins t=0!
    """
    T = MASTER_CYCLE_SEC
    t_calm_end = 123.0 + panic_delay
    t_gone = 126.4 + panic_delay * 0.65
    t_return_start = 143.2 + return_delay

    lut = _arc_length_lut(waypoints, z_weight=85.0)
    eps_s = 1.0 / (n_calm_samples * 10.0)

    kt_vals: list[str] = []
    trans_vals: list[str] = []
    rot_vals: list[str] = []
    scale_vals: list[str] = []
    op_vals: list[str] = []

    def sample_calm(t_sec: float) -> tuple[float, float, float, float, float, float]:
        # Map t_sec in [0, t_calm_end] -> n_calm_loops full smooth loops
        s = ((t_sec / t_calm_end) * n_calm_loops + phase_offset) % 1.0
        u = _u_for_arc(lut, s)
        um = _u_for_arc(lut, s - eps_s)
        up = _u_for_arc(lut, s + eps_s)

        x, y, z = _eval_closed_catmull_3d(waypoints, u)
        xm, ym, zm = _eval_closed_catmull_3d(waypoints, um)
        xp, yp, zp = _eval_closed_catmull_3d(waypoints, up)

        bob = bob_amp * math.sin(2.0 * math.pi * bob_cycles * (t_sec / t_calm_end) + phase_offset * 19.0)
        bob_v = bob_amp * 2.0 * math.pi * bob_cycles * math.cos(2.0 * math.pi * bob_cycles * (t_sec / t_calm_end) + phase_offset * 19.0)

        px = x + dx_off
        py = y + dy_off + bob

        vx = (xp - xm) / (2.0 * eps_s)
        vy = (yp - ym) / (2.0 * eps_s) + bob_v * 0.08
        vz = (zp - zm) / (2.0 * eps_s)

        vh = math.hypot(vx, vz * 95.0) + 1e-6
        yaw_sx = math.tanh(vx / (abs(vz) * 58.0 + 38.0))
        if abs(yaw_sx) < 0.28:
            yaw_sx = 0.28 if yaw_sx >= 0.0 else -0.28

        z_clamped = max(-1.0, min(1.0, z))
        depth_s = base_scale * (0.88 + 0.16 * z_clamped)
        sx = depth_s * yaw_sx
        sy = depth_s

        raw_pitch = math.degrees(math.atan2(vy, vh))
        world_rot = max(-18.0, min(18.0, raw_pitch * yaw_sx))

        sun_boost = 0.10 * math.exp(-((px - 490.0) / 140.0) ** 2) * _smoothstep(108.0, 62.0, py)
        op = max(0.42, min(0.96, base_opacity * (0.76 + 0.24 * z_clamped) + sun_boost))
        return px, py, world_rot, sx, sy, op

    def push(t_sec: float, px: float, py: float, rot: float, sx: float, sy: float, op: float) -> None:
        kt_vals.append(_fmt_kt(t_sec / T))
        trans_vals.append(f"{px:.0f},{py:.0f}")
        rot_vals.append(f"{rot:.0f}")
        scale_vals.append(f"{_fmt_n(sx, 2)},{_fmt_n(sy, 2)}")
        op_vals.append(_fmt_n(op, 2))

    # Phase 1: Calm multi-preset 3D aquarium cruising (0 .. t_calm_end)
    for k in range(n_calm_samples + 1):
        t_cur = t_calm_end * (k / n_calm_samples)
        px, py, rot, sx, sy, op = sample_calm(t_cur)
        push(t_cur, px, py, rot, sx, sy, op)

    # Record exact pose at panic onset & exact t=0 start pose
    px_p, py_p, _, _, sy_p, op_p = sample_calm(t_calm_end)
    px_0, py_0, rot_0, sx_0, sy_0, op_0 = sample_calm(0.0)

    # Phase 2: PANIC! Snap right & dart rapidly off the right edge before the shark arrives!
    t_snap = t_calm_end + 0.35
    flee_y1 = max(62.0, min(104.0, py_p + flee_y_bias))
    flee_y2 = max(64.0, min(104.0, py_p + flee_y_bias * 0.5))
    push(t_snap, min(740.0, px_p + 28.0), flee_y1, -6.0 if flee_y_bias < 0 else 5.0, base_scale * 1.02, base_scale * 1.02, min(0.95, op_p + 0.08))
    push((t_snap + t_gone) * 0.5, min(760.0, (px_p + 795.0) * 0.55), flee_y2, -2.0, base_scale * 1.00, base_scale * 1.00, 0.90)
    push(t_gone, 805.0, flee_y2, 0.0, base_scale, base_scale, 0.0)

    # Phase 3: Silently reposition off left edge (opacity 0!) while Great White Shark passes
    push(t_gone + 0.15, -55.0, py_0 + 4.0, 0.0, base_scale, base_scale, 0.0)
    push(t_return_start, -48.0, py_0 + 4.0, 0.0, base_scale, base_scale, 0.0)

    # Phase 4: Cautiously swim back in from the LEFT edge and regroup right into t=0 pose!
    t_rem = T - t_return_start
    push(t_return_start + t_rem * 0.18, 45.0, py_0 + 6.0, -3.0, base_scale * 0.96, base_scale * 0.96, 0.72)
    push(t_return_start + t_rem * 0.55, px_0 * 0.58, py_0 + 3.0, -2.0, base_scale * 1.00, base_scale * 1.00, 0.86)
    push(T, px_0, py_0, rot_0, sx_0, sy_0, op_0)

    # Ensure exact 0 and 1 endpoints
    kt_vals[0] = "0"
    kt_vals[-1] = "1"
    init_pose = (trans_vals[0], rot_vals[0], scale_vals[0], op_vals[0])
    return (
        ";".join(kt_vals),
        ";".join(trans_vals),
        ";".join(rot_vals),
        ";".join(scale_vals),
        ";".join(op_vals),
        init_pose,
    )


def _compile_calm_fish_track(
    waypoints: list[tuple[float, float, float]],
    n_samples: int,
    base_scale: float,
    phase_offset: float,
    dx_off: float,
    dy_off: float,
    bob_amp: float,
    bob_cycles: int,
    base_opacity: float,
) -> tuple[str, str, str, str, tuple[str, str, str, str]]:
    """Compile a pure infinite closed 3D aquarium loop (no shark panic) for Snowline Summer."""
    lut = _arc_length_lut(waypoints, z_weight=85.0)
    eps_s = 1.0 / (n_samples * 10.0)
    trans_vals, rot_vals, scale_vals, op_vals = [], [], [], []
    for k in range(n_samples):
        s = (k / n_samples + phase_offset) % 1.0
        u = _u_for_arc(lut, s)
        um = _u_for_arc(lut, s - eps_s)
        up = _u_for_arc(lut, s + eps_s)
        x, y, z = _eval_closed_catmull_3d(waypoints, u)
        xm, ym, zm = _eval_closed_catmull_3d(waypoints, um)
        xp, yp, zp = _eval_closed_catmull_3d(waypoints, up)
        bob = bob_amp * math.sin(2.0 * math.pi * bob_cycles * s + phase_offset * 19.0)
        bob_v = bob_amp * 2.0 * math.pi * bob_cycles * math.cos(2.0 * math.pi * bob_cycles * s + phase_offset * 19.0)
        px, py = x + dx_off, y + dy_off + bob
        vx = (xp - xm) / (2.0 * eps_s)
        vy = (yp - ym) / (2.0 * eps_s) + bob_v * 0.25
        vz = (zp - zm) / (2.0 * eps_s)
        vh = math.hypot(vx, vz * 95.0) + 1e-6
        yaw_sx = math.tanh(vx / (abs(vz) * 58.0 + 38.0))
        if abs(yaw_sx) < 0.28:
            yaw_sx = 0.28 if yaw_sx >= 0.0 else -0.28
        z_clamped = max(-1.0, min(1.0, z))
        depth_s = base_scale * (0.88 + 0.16 * z_clamped)
        sx, sy = depth_s * yaw_sx, depth_s
        world_rot = max(-18.0, min(18.0, math.degrees(math.atan2(vy, vh)) * yaw_sx))
        sun_boost = 0.10 * math.exp(-((px - 490.0) / 140.0) ** 2) * _smoothstep(108.0, 62.0, py)
        op = max(0.42, min(0.96, base_opacity * (0.76 + 0.24 * z_clamped) + sun_boost))
        trans_vals.append(f"{px:.0f},{py:.0f}")
        rot_vals.append(f"{world_rot:.0f}")
        scale_vals.append(f"{_fmt_n(sx, 2)},{_fmt_n(sy, 2)}")
        op_vals.append(_fmt_n(op, 2))
    trans_vals.append(trans_vals[0])
    rot_vals.append(rot_vals[0])
    scale_vals.append(scale_vals[0])
    op_vals.append(op_vals[0])
    return (
        ";".join(trans_vals),
        ";".join(rot_vals),
        ";".join(scale_vals),
        ";".join(op_vals),
        (trans_vals[0], rot_vals[0], scale_vals[0], op_vals[0]),
    )


def build_summer_fish_svg(include_shark: bool = True) -> str:
    """Four silver minnows on 3D aquarium loops, optionally choreographed with a Great White Shark."""
    circuit_a = [
        (376.0, 96.0, 0.78),
        (485.0, 88.0, 0.88),
        (586.0, 80.0, 0.72),
        (626.0, 78.0, -0.08),
        (582.0, 74.0, -0.74),
        (455.0, 70.0, -0.86),
        (325.0, 76.0, -0.78),
        (218.0, 86.0, -0.45),
        (184.0, 90.0, 0.25),
        (232.0, 94.0, 0.84),
        (355.0, 100.0, 0.90),
        (472.0, 88.0, 0.66),
        (518.0, 84.0, -0.05),
        (465.0, 83.0, -0.58),
        (320.0, 90.0, -0.46),
        (165.0, 88.0, -0.18),
        (106.0, 91.0, 0.36),
        (162.0, 97.0, 0.82),
        (270.0, 100.0, 0.84),
    ]

    circuit_b = [
        (414.0, 90.0, 0.66),
        (512.0, 78.0, 0.82),
        (606.0, 76.0, 0.56),
        (648.0, 87.0, 0.02),
        (608.0, 95.0, -0.68),
        (475.0, 92.0, -0.78),
        (338.0, 78.0, -0.66),
        (206.0, 82.0, -0.42),
        (134.0, 88.0, 0.16),
        (178.0, 95.0, 0.74),
        (296.0, 98.0, 0.76),
    ]

    def minnow_body(wag: float) -> str:
        return (
            f"<path d='M-5.2,0L-10.2,-3.2L-8.2,0L-10.2,3.2Z' fill='#82b5c4' opacity='0.82'>"
            f"<animateTransform attributeName='transform' type='rotate' values='-11 -5.2 0;11 -5.2 0;-11 -5.2 0' dur='{wag:.2f}s' repeatCount='indefinite'/>"
            f"</path>"
            f"<path d='M-1.8,-1.8L0.8,-3.5L2.2,-1.6Z' fill='#9ad0de' opacity='0.52'/>"
            f"<path d='M-6,0C-3,-2.5,2.8,-2.5,7.6,0C2.8,2.3,-3,2.3,-6,0Z' fill='url(#fBody)'/>"
            f"<path d='M-3.6,-0.9C-0.5,-2,3.4,-1.7,6,-0.3C2.7,-0.8,-0.6,-0.9,-3.6,-0.9Z' fill='#effbfd' opacity='0.94'/>"
            f"<circle cx='5' cy='-0.35' r='0.58' fill='#0e212a'/>"
        )

    fish_els: list[str] = []
    shark_defs = ""
    shark_body_svg = ""

    if include_shark:
        fish_configs = [
            (circuit_a, 2, 42, 1.12, 0.000, 0.0, 0.0, 1.8, 10, 0.92, 0.46, 0.00, 0.00, -7.0),
            (circuit_a, 2, 42, 0.96, -0.014, -4.0, 5.5, 2.0, 9, 0.84, 0.42, 0.25, 0.95, 6.0),
            (circuit_b, 3, 40, 0.94, 0.000, 0.0, 0.0, 2.0, 11, 0.86, 0.40, 0.15, 0.55, -10.0),
            (circuit_b, 3, 40, 0.82, -0.018, -3.0, -5.0, 1.7, 12, 0.78, 0.36, 0.40, 1.45, 8.0),
        ]
        for circ, loops, n_s, sc, ph, dx_o, dy_o, b_amp, b_cyc, op, wag, p_del, r_del, f_dy in fish_configs:
            kt, t_v, r_v, s_v, o_v, (t0, r0, s0, o0) = _compile_choreographed_fish_track(
                circ, loops, n_s, sc, ph, dx_o, dy_o, b_amp, b_cyc, op, p_del, r_del, f_dy
            )
            fish_els.append(
                f"<g transform='translate({t0})' opacity='{o0}'>"
                f"<animateTransform attributeName='transform' type='translate' keyTimes='{kt}' values='{t_v}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>"
                f"<animate attributeName='opacity' keyTimes='{kt}' values='{o_v}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>"
                f"<g transform='rotate({r0})'>"
                f"<animateTransform attributeName='transform' type='rotate' keyTimes='{kt}' values='{r_v}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>"
                f"<g transform='scale({s0})'>"
                f"<animateTransform attributeName='transform' type='scale' keyTimes='{kt}' values='{s_v}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>"
                f"{minnow_body(wag)}</g></g></g>"
            )

        sh_kt, sh_tr, sh_rt, sh_op, sh_init = _shark_motion_keyframes(y_origin=-20.3)
        shark_defs = f"""
    <linearGradient id='shBodyG' x1='0' y1='14' x2='0' y2='54' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#487484'/>
      <stop offset='34%' stop-color='#2c4c5a'/>
      <stop offset='66%' stop-color='#1f3844'/>
      <stop offset='100%' stop-color='#162832'/>
    </linearGradient>
    <linearGradient id='shBellyG' x1='45' y1='26' x2='128' y2='36' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#a2ccd8' stop-opacity='0'/>
      <stop offset='32%' stop-color='#a6d0dc' stop-opacity='0.34'/>
      <stop offset='78%' stop-color='#c8e7ef' stop-opacity='0.44'/>
      <stop offset='100%' stop-color='#c8e7ef' stop-opacity='0.10'/>
    </linearGradient>
    <path id='shP' d='{SHARK_CC0_PATH}'/>
    <clipPath id='shClip'>
      <use href='#shP'/>
    </clipPath>
    <filter id='shWaterHaze' x='-6%' y='-6%' width='112%' height='112%'>
      <feGaussianBlur stdDeviation='0.45'/>
    </filter>"""
        shark_body_svg = f"""
    <g transform='translate({sh_init})' opacity='0' filter='url(#shWaterHaze)'>
      <animateTransform attributeName='transform' type='translate' keyTimes='{sh_kt}' values='{sh_tr}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>
      <animate attributeName='opacity' keyTimes='{sh_kt}' values='{sh_op}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>
      <g transform='rotate(0 74 15)'>
        <animateTransform attributeName='transform' type='rotate' keyTimes='{sh_kt}' values='{sh_rt}' dur='{MASTER_CYCLE_SEC:.0f}s' repeatCount='indefinite'/>
        <g opacity='0.92'>
          <use href='#shP' fill='url(#shBodyG)'/>
          <g clip-path='url(#shClip)'>
            <path d='M48,30C70,33.5,96,36,129,27L129,39C106,39.5,92,38.5,84,38.5C70,38.5,58,36,48,33Z' fill='url(#shBellyG)'/>
            <path d='M84,37L98,37L83,57L79,56Z' fill='#14252e' opacity='0.54'/>
            <path d='M25,21C48,17.5,76,15.5,107,18C118,19.5,127,22,131,24.5' fill='none' stroke='#b6eaf5' stroke-width='1.45' opacity='0.56'/>
            <g stroke='#0b1820' stroke-width='0.75' stroke-linecap='round' opacity='0.64' fill='none'>
              <path d='M96.5,21.5Q95.6,25,96.6,28.5'/>
              <path d='M98.8,21.4Q97.9,25,98.9,28.6'/>
              <path d='M101.1,21.4Q100.2,25,101.2,28.6'/>
              <path d='M103.3,21.6Q102.4,25,103.4,28.5'/>
              <path d='M105.4,22.0Q104.6,25,105.5,28.2'/>
            </g>
            <path d='M116,28.5Q122,27.5,127,26.8' fill='none' stroke='#0b1820' stroke-width='0.85' opacity='0.56' stroke-linecap='round'/>
            <circle cx='117.5' cy='22.2' r='1.15' fill='#081217'/>
            <circle cx='117.9' cy='21.8' r='0.35' fill='#b4e6f0' opacity='0.65'/>
          </g>
        </g>
      </g>
    </g>"""
    else:
        # Pure calm multi-preset 3D looping aquarium (coprime 62s x 47s = ~48 min combined cycle!)
        calm_configs = [
            (circuit_a, 62, 54, 1.12, 0.000, 0.0, 0.0, 1.8, 6, 0.92, 0.46),
            (circuit_a, 62, 54, 0.96, -0.016, -4.0, 5.5, 2.0, 5, 0.84, 0.42),
            (circuit_b, 47, 46, 0.94, 0.000, 0.0, 0.0, 2.0, 5, 0.86, 0.40),
            (circuit_b, 47, 46, 0.82, -0.021, -3.0, -5.0, 1.7, 6, 0.78, 0.36),
        ]
        for circ, dur, n_s, sc, ph, dx_o, dy_o, b_amp, b_cyc, op, wag in calm_configs:
            t_v, r_v, s_v, o_v, (t0, r0, s0, o0) = _compile_calm_fish_track(
                circ, n_s, sc, ph, dx_o, dy_o, b_amp, b_cyc, op
            )
            fish_els.append(
                f"<g transform='translate({t0})' opacity='{o0}'>"
                f"<animateTransform attributeName='transform' type='translate' values='{t_v}' dur='{dur}s' repeatCount='indefinite'/>"
                f"<animate attributeName='opacity' values='{o_v}' dur='{dur}s' repeatCount='indefinite'/>"
                f"<g transform='rotate({r0})'>"
                f"<animateTransform attributeName='transform' type='rotate' values='{r_v}' dur='{dur}s' repeatCount='indefinite'/>"
                f"<g transform='scale({s0})'>"
                f"<animateTransform attributeName='transform' type='scale' values='{s_v}' dur='{dur}s' repeatCount='indefinite'/>"
                f"{minnow_body(wag)}</g></g></g>"
            )

    return f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 760 124' preserveAspectRatio='xMidYMin slice'>
  <defs>
    <linearGradient id='fBody' x1='0' y1='-2.6' x2='0' y2='2.6' gradientUnits='userSpaceOnUse'>
      <stop offset='0%' stop-color='#e4f8fc'/>
      <stop offset='48%' stop-color='#85bac8'/>
      <stop offset='100%' stop-color='#2f5160'/>
    </linearGradient>{shark_defs}
    <linearGradient id='fishEdgeFade' x1='0' y1='0' x2='1' y2='0'>
      <stop offset='0%' stop-color='#fff' stop-opacity='0'/>
      <stop offset='6%' stop-color='#fff' stop-opacity='1'/>
      <stop offset='94%' stop-color='#fff' stop-opacity='1'/>
      <stop offset='100%' stop-color='#fff' stop-opacity='0'/>
    </linearGradient>
    <mask id='fishMask'>
      <rect x='0' y='0' width='760' height='124' fill='url(#fishEdgeFade)'/>
    </mask>
  </defs>

  <g mask='url(#fishMask)'>{shark_body_svg}
    {"".join(fish_els)}
  </g>
</svg>"""


def generate_summer_css(include_shark: bool = True) -> str:
    rays_uri = svg_data_uri(build_summer_rays_svg())
    wave_uri = svg_data_uri(build_summer_wave_svg(include_shark=include_shark))
    caustics_uri = svg_data_uri(build_summer_caustics_svg())
    fish_uri = svg_data_uri(build_summer_fish_svg(include_shark=include_shark))

    variant_note = (
        "multi-preset 3D looping silver minnows, and a 2.5-minute Great White Shark pass!"
        if include_shark
        else "and silver minnows swimming in natural multi-preset 3D loops."
    )

    return f"""/* Waterline — Realistic underwater composer: separated volumetric golden sunbeams,
   choppy raised 3D rounded-corner water crest, organic non-geometric morphing caustics,
   {variant_note} */

@keyframes wl-fade {{
  from {{
    opacity: 0;
  }}
  to {{
    opacity: 1;
  }}
}}

div:has(> [data-chat-composer-main-surface="true"]) {{
  position: relative;
}}

/* Choppy raised 3D translucent water surface + emergent shark dorsal fin & wake above the waves */
div:has(> [data-chat-composer-main-surface="true"])::before {{
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  top: -28px;
  height: 56px;
  pointer-events: none;
  z-index: 30;
  will-change: opacity;
  background: {wave_uri} no-repeat center top / 100% 100%;
  animation: wl-fade 1.2s ease-out both;
}}

/* Separated volumetric golden sunbeams descending onto the raised water surface */
div:has(> [data-chat-composer-main-surface="true"])::after {{
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: calc(100% - 14px);
  height: 220px;
  pointer-events: none;
  z-index: 24;
  will-change: opacity;
  background: {rays_uri} no-repeat center bottom / 100% 100%;
  -webkit-mask-image: linear-gradient(to top, #000 0%, #000f 62%, transparent 100%);
  mask-image: linear-gradient(to top, #000 0%, #000f 62%, transparent 100%);
  animation: wl-fade 1.6s ease-out both;
}}

/* Hide cleanly when a composer banner attaches WITHOUT resetting SMIL timelines (never display:none!) */
div:has(> [data-chat-composer-main-surface="true"]):has([data-composer-banner-surface])::before,
div:has(> [data-chat-composer-main-surface="true"]):has([data-composer-banner-surface])::after {{
  opacity: 0 !important;
  visibility: hidden !important;
}}

/* Seamless dark underwater card shell — remove flat top border when water crest is active */
[data-slot="composer-host"]:has([data-chat-composer-form]):not(:has([data-composer-banner-surface])) {{
  background-color: #13171b !important;
  border-top-color: transparent !important;
  border-left-color: rgba(154, 206, 218, 0.16) !important;
  border-right-color: rgba(154, 206, 218, 0.16) !important;
  border-bottom-color: rgba(154, 206, 218, 0.14) !important;
}}

/* Underwater interior: organic dissolving caustics OVER swimming fish & shark (top-locked so shark fin+body never drift!) */
[data-slot="composer-host"] [data-chat-composer-main-surface] {{
  background-color: #13171b !important;
  background-image:
    {caustics_uri},
    {fish_uri},
    radial-gradient(ellipse 40% 62% at 64% 0%, rgba(246, 218, 150, 0.17) 0%, rgba(92, 174, 192, 0.13) 44%, transparent 100%),
    linear-gradient(180deg, rgba(28, 66, 78, 0.66) 0%, rgba(21, 44, 54, 0.40) 30%, rgba(17, 25, 31, 0.18) 64%, rgba(19, 23, 27, 0) 100%) !important;
  background-position: center top, center top, 0 0, 0 0 !important;
  background-repeat: no-repeat, no-repeat, no-repeat, no-repeat !important;
  background-size: 100% 128px, 100% 124px, 100% 100%, 100% 100% !important;
  border-left-color: rgba(154, 206, 218, 0.16) !important;
  border-right-color: rgba(154, 206, 218, 0.16) !important;
  border-bottom-color: rgba(154, 206, 218, 0.14) !important;
}}

[data-slot="composer-host"]:not(:has([data-composer-banner-surface])) [data-chat-composer-main-surface] {{
  border-top-color: transparent !important;
}}

[data-slot="composer-host"]:has([data-chat-composer-form]):not(:has([data-composer-banner-surface="attached"])),
[data-slot="composer-host"]:has([data-composer-banner-surface="attached"]) [data-chat-composer-main-surface] {{
  box-shadow:
    0 14px 36px -14px rgba(0, 0, 0, 0.80),
    inset 0 -1px 0 rgba(138, 202, 216, 0.08) !important;
  transition: box-shadow 220ms ease !important;
}}

[data-slot="composer-host"]:has([data-chat-composer-form]):not(:has([data-composer-banner-surface="attached"])):focus-within,
[data-slot="composer-host"]:has([data-composer-banner-surface="attached"]) [data-chat-composer-main-surface]:focus-within {{
  box-shadow:
    0 16px 40px -12px rgba(0, 0, 0, 0.86),
    0 0 28px -8px rgba(126, 202, 216, 0.22),
    inset 0 -1px 0 rgba(156, 216, 228, 0.14) !important;
}}

@media (prefers-reduced-motion: reduce) {{
  div:has(> [data-chat-composer-main-surface="true"])::before,
  div:has(> [data-chat-composer-main-surface="true"])::after {{
    animation: none !important;
    opacity: 1;
  }}
}}
"""



def main() -> None:
    waterline_css = generate_summer_css(include_shark=False)
    shark_css = generate_summer_css(include_shark=True)
    (VARIANTS_DIR / "waterline.css").write_text(waterline_css, encoding="utf-8")
    (VARIANTS_DIR / "shark.css").write_text(shark_css, encoding="utf-8")
    print(f"Generated waterline.css ({len(waterline_css):,} bytes)")
    print(f"Generated shark.css ({len(shark_css):,} bytes)")


if __name__ == "__main__":
    main()
