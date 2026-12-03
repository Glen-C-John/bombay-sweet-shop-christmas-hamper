#!/usr/bin/env python3
"""Generate editable Inkscape SVG & Illustrator-compatible packaging files for
Bombay Sweet Shop's Limited Edition Christmas Hamper:
  1. Hero 3D Studio Presentation (matching the reference photo + personal touch)
  2. Complete Packaging Model & Structural Dielines with Full Millimeter Dimensions
  3. Print-Ready Master Production Sheet + Flat Lid Dieline
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

PALETTE = {
    "emerald": "#144634",
    "emerald_light": "#1E5E46",
    "emerald_dark": "#0C2B1F",
    "crimson": "#B72D35",
    "crimson_dark": "#8D1C24",
    "coral": "#D5494B",
    "coral_light": "#E6675D",
    "gold": "#D4A448",
    "gold_light": "#ECC774",
    "gold_dark": "#9E7328",
    "cream": "#F6EFE1",
    "cream_warm": "#EDE0CA",
    "ink_dark": "#2C2119",
    "dim_blue": "#1F5E8C",
    "cut_magenta": "#E6007E",
    "fold_cyan": "#00AEEF",
}

# Verified physical millimeter specifications (rigid kappa box + lift-out tray)
DIMS = {
    "lid_w": 249, "lid_d": 179, "lid_h": 24, "turn_in": 15,
    "base_w": 242, "base_d": 172, "base_h": 56,
    "tray_w": 234, "tray_d": 164, "tray_h": 36,
    "cell_w": 56, "cell_d": 52, "card_bay_w": 114,
    "board_t": 2.0, "divider_t": 1.5,
    "ribbon_w": 22, "total_h": 62, "bleed_mm": 3,
    "band_w": 96, "band_h": 44,
    "tag_w": 76, "tag_h": 48,
    "gcard_w": 110, "gcard_h": 48,
}

MITHAI_MENU = [
    ("M01", "Kaju Pistachio Barfi"),
    ("M02", "Pista Rose Fudge"),
    ("M03", "Caramel Fig Halwa"),
    ("M04", "Saffron Besan Crumble"),
    ("M05", "Star-Anise Orange Barfi"),
    ("M06", "Spiced Khoya Doda"),
    ("M07", "Roasted Almond Chikki"),
    ("M08", "Sesame Puffed Brittle"),
    ("M09", "Toasted Til Gur Bar"),
    ("M10", "Dark Choco Rose Mithai"),
]


def affine_matrix(p0, px, py, w, h):
    """Return SVG matrix(a,b,c,d,e,f) mapping [0..w]x[0..h] to parallelogram (p0, px, py)."""
    a = (px[0] - p0[0]) / w
    b = (px[1] - p0[1]) / w
    c = (py[0] - p0[0]) / h
    d = (py[1] - p0[1]) / h
    return f"matrix({a:.5f},{b:.5f},{c:.5f},{d:.5f},{p0[0]:.2f},{p0[1]:.2f})"


def map_uv(p0, px, py, u, v, w=1.0, h=1.0):
    """Map local (u, v) on [0..w]x[0..h] to 2D canvas coordinates."""
    su, sv = u / w, v / h
    return (
        p0[0] + su * (px[0] - p0[0]) + sv * (py[0] - p0[0]),
        p0[1] + su * (px[1] - p0[1]) + sv * (py[1] - p0[1]),
    )


def poly_pts(pts):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def star_path(cx, cy, r_outer, r_inner, points=8, rot=0.0):
    coords = []
    for i in range(points * 2):
        ang = math.radians(rot + i * (180.0 / points) - 90.0)
        # Match photo's alternating cardinal/diagonal starburst needle lengths on 8-pt stars
        if points == 8 and i % 2 == 0:
            r = r_outer if (i // 2) % 2 == 0 else r_outer * 0.72
        else:
            r = r_outer if i % 2 == 0 else r_inner
        coords.append(f"{cx + r * math.cos(ang):.2f},{cy + r * math.sin(ang):.2f}")
    return f"M {' L '.join(coords)} Z"


def draw_star(cx, cy, r=13, points=8, color=PALETTE["gold_light"], rot=0.0):
    d = star_path(cx, cy, r, r * (0.22 if points == 8 else 0.24), points=points, rot=rot)
    return (
        f'<g><path d="{d}" fill="{color}"/>'
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r*0.14:.2f}" fill="#FFF9E6" opacity="0.9"/></g>'
    )


def draw_pomegranate(cx, cy, s=1.0, rot=0.0):
    """Whole folk-botanical ruby pomegranate matching the reference illustration."""
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
      <!-- Fluted calyx crown with golden stamens -->
      <path d="M -8,-25 L -13,-37 L -5,-31 L 0,-41 L 5,-31 L 13,-37 L 8,-25 Z"
            fill="#A61D2A" stroke="#761019" stroke-width="1.0" stroke-linejoin="round"/>
      <circle cx="-11" cy="-38" r="1.4" fill="{PALETTE['gold_light']}"/>
      <circle cx="0" cy="-42" r="1.6" fill="{PALETTE['gold_light']}"/>
      <circle cx="11" cy="-38" r="1.4" fill="{PALETTE['gold_light']}"/>
      <!-- Plump whole fruit silhouette -->
      <path d="M 0,-27 C 19,-26 29,-11 27,7 C 25,24 12,31 0,32 C -12,31 -25,24 -27,7 C -29,-11 -19,-26 0,-27 Z"
            fill="url(#grad-pomegranate)" stroke="#6E0F18" stroke-width="1.2"/>
      <!-- Subtle shading & botanical stipple rib lines (as in photo) -->
      <path d="M -13,-16 C -21,-5 -20,13 -9,23" fill="none" stroke="#EA6B6E" stroke-width="3.4" stroke-linecap="round" opacity="0.65"/>
      <path d="M -4,-20 C -11,-8 -10,12 -2,24" fill="none" stroke="#F7B3AA" stroke-width="1.1" stroke-dasharray="2,3" opacity="0.65"/>
      <path d="M 7,-19 C 16,-8 17,12 8,24" fill="none" stroke="#6B0E17" stroke-width="1.5" opacity="0.55"/>
      <path d="M 14,-11 C 21,-1 21,11 14,20" fill="none" stroke="#E5C07B" stroke-width="0.9" stroke-dasharray="1.5,3" opacity="0.55"/>
      <ellipse cx="-11" cy="-11" rx="4.2" ry="6.5" transform="rotate(-20 -11 -11)" fill="#FAB7B5" opacity="0.4"/>
      <path d="M -2,31 L 0,36 L 2,31" fill="#6E0F18"/>
    </g>"""


def draw_orange_slice(cx, cy, s=1.0, rot=0.0, half=True):
    """3D tilted citrus wedge matching the reference photo's orange slices."""
    if half:
        segs = []
        for i in range(5):
            a0 = math.radians(14 + i * 31)
            a1 = math.radians(14 + (i + 1) * 31 - 5)
            r1, r2 = 5.0, 21.5
            x0, y0 = r1 * math.cos(a0), r1 * math.sin(a0)
            x1, y1 = r2 * math.cos(a0), r2 * math.sin(a0)
            x2, y2 = r2 * math.cos(a1), r2 * math.sin(a1)
            x3, y3 = r1 * math.cos(a1), r1 * math.sin(a1)
            segs.append(
                f'<path d="M {x0:.1f},{y0:.1f} L {x1:.1f},{y1:.1f} '
                f'A {r2},{r2} 0 0,1 {x2:.1f},{y2:.1f} L {x3:.1f},{y3:.1f} Z" '
                f'fill="#F6AA2D" stroke="#FDE084" stroke-width="0.7"/>'
            )
        return f"""
        <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
          <!-- Tilted outer peel curve giving 3D boat-wedge look -->
          <path d="M -31,-1 C -25,17 25,17 31,-1 C 28,23 -28,23 -31,-1 Z" fill="#D56C10"/>
          <path d="M -30,0 A 30,27 0 0,0 30,0 C 20,-5 -20,-5 -30,0 Z" fill="#EC861B" stroke="#9B4C08" stroke-width="1.0"/>
          <path d="M -25,0 A 25,22 0 0,0 25,0 Z" fill="#FCE9BF"/>
          {''.join(segs)}
        </g>"""
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
      <!-- Whole golden mandarin/kumquat pair like on box skirt -->
      <path d="M -4,-20 Q -14,-30 -24,-24 Q -14,-15 -4,-20 Z" fill="#28754A"/>
      <ellipse cx="0" cy="2" rx="22" ry="20" fill="#EA8F1E" stroke="#A6550B" stroke-width="1.0"/>
      <ellipse cx="-7" cy="-5" rx="7" ry="4.5" transform="rotate(-28 -7 -5)" fill="#F9BE4F" opacity="0.6"/>
      <circle cx="0" cy="-16" r="2.2" fill="#7D420B"/>
    </g>"""


def draw_holly_leaf(cx, cy, s=1.0, rot=0.0):
    left_half = (
        "M 0,25 C -5,17 -14,16 -19,17 C -14,8 -16,1 -21,-3 "
        "C -13,-7 -13,-14 -16,-20 C -7,-19 -3,-25 0,-31 Z"
    )
    right_half = (
        "M 0,25 C 5,17 14,16 19,17 C 14,8 16,1 21,-3 "
        "C 13,-7 13,-14 16,-20 C 7,-19 3,-25 0,-31 Z"
    )
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
      <path d="{left_half}" fill="#145136"/>
      <path d="{right_half}" fill="#2A7A4C"/>
      <path d="M 0,25 L 0,-30 M 0,11 L -13,13 M 0,-3 L 14,-3 M 0,-13 L -11,-15"
            fill="none" stroke="#85BF8F" stroke-width="1.0" stroke-linecap="round" opacity="0.6"/>
    </g>"""


def draw_holly_cluster(cx, cy, s=1.0, rot=0.0, leaf_count=3):
    leaves_cfg = [(-22, -4, -54, 0.92), (20, -6, 48, 0.92), (0, -21, 3, 1.0)][:leaf_count]
    parts = [draw_holly_leaf(lx, ly, ls, lr) for lx, ly, lr, ls in leaves_cfg]
    berries = [(0, 6, 5.2), (-7, 11, 4.7), (7, 10, 4.8), (1, 15, 4.3)]
    berry_svg = [
        f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#CA2432" stroke="#781019" stroke-width="0.8"/>'
        f'<circle cx="{bx-1.5:.1f}" cy="{by-1.6:.1f}" r="{br*0.32:.1f}" fill="#FFA8AC"/>'
        for bx, by, br in berries
    ]
    return (
        f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">'
        + "".join(parts)
        + "".join(berry_svg)
        + "</g>"
    )


def draw_almond(cx, cy, s=1.0, rot=0.0):
    """Grooved roasted almond matching the reference photo."""
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
      <path d="M 0,-22 C 13,-10 15,13 0,22 C -15,13 -13,-10 0,-22 Z"
            fill="url(#grad-almond)" stroke="#7B481A" stroke-width="1.1"/>
      <path d="M 0,-20 C 9,-9 10,11 0,20" fill="none" stroke="#8A521E" stroke-width="1.2" opacity="0.5"/>
      <path d="M -5,-12 Q -7,2 -3,14 M 4,-13 Q 7,2 4,14 M 0,-16 L 0,17"
            fill="none" stroke="#754113" stroke-width="1.1" opacity="0.65" stroke-linecap="round"/>
    </g>"""


def draw_pistachio(cx, cy, s=1.0, rot=0.0):
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
      <ellipse cx="0" cy="0" rx="8.5" ry="12.5" fill="#E8DABF" stroke="#B69F78" stroke-width="1"/>
      <ellipse cx="1.5" cy="0" rx="5.2" ry="10" fill="#7EA53D"/>
      <ellipse cx="-2" cy="-2" rx="1.8" ry="5.5" fill="#ACCD6A" opacity="0.65"/>
    </g>"""


def draw_berry_bud_sprig(cx, cy, s=1.0, rot=0.0):
    """Curving ruby stem with tiny festive buds seen along ribbon in photo."""
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f}) scale({s:.3f})">
      <path d="M 0,18 Q 10,2 18,-12 M 8,4 Q 20,8 25,2" fill="none" stroke="#9B212A" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="19" cy="-13" r="4.2" fill="#CD2634"/>
      <circle cx="26" cy="1" r="3.6" fill="#DF414A"/>
      <circle cx="10" cy="-6" r="3.2" fill="#B71E2B"/>
    </g>"""


def draw_brand_plaque(cx, cy, w=452, h=278):
    """Exact scalloped notched cream plaque + Bombay Sweet Shop crest."""
    hw, hh = w / 2.0, h / 2.0
    # Concave notched corners + bowed scalloped sides matching reference photo
    sc = (
        f"M 0,{-hh:.1f} "
        f"C {hw*0.36:.1f},{-hh-8:.1f} {hw*0.60:.1f},{-hh+8:.1f} {hw*0.77:.1f},{-hh+10:.1f} "
        f"C {hw*0.84:.1f},{-hh+28:.1f} {hw-16:.1f},{-hh*0.64:.1f} {hw:.1f},{-hh*0.42:.1f} "
        f"C {hw+12:.1f},{-hh*0.15:.1f} {hw+12:.1f},{hh*0.15:.1f} {hw:.1f},{hh*0.42:.1f} "
        f"C {hw-16:.1f},{hh*0.64:.1f} {hw*0.84:.1f},{hh-28:.1f} {hw*0.77:.1f},{hh-10:.1f} "
        f"C {hw*0.60:.1f},{hh-8:.1f} {hw*0.36:.1f},{hh+8:.1f} 0,{hh:.1f} "
        f"C {-hw*0.36:.1f},{hh+8:.1f} {-hw*0.60:.1f},{hh-8:.1f} {-hw*0.77:.1f},{hh-10:.1f} "
        f"C {-hw*0.84:.1f},{hh-28:.1f} {-hw+16:.1f},{hh*0.64:.1f} {-hw:.1f},{hh*0.42:.1f} "
        f"C {-hw-12:.1f},{hh*0.15:.1f} {-hw-12:.1f},{-hh*0.15:.1f} {-hw:.1f},{-hh*0.42:.1f} "
        f"C {-hw+16:.1f},{-hh*0.64:.1f} {-hw*0.84:.1f},{-hh+28:.1f} {-hw*0.77:.1f},{-hh+10:.1f} "
        f"C {-hw*0.60:.1f},{-hh+8:.1f} {-hw*0.36:.1f},{-hh-8:.1f} 0,{-hh:.1f} Z"
    )
    scrolls = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * (hw * 0.72), sy * (hh * 0.66)
            scrolls.append(
                f'<path d="M {px:.1f},{py:.1f} q {-sx*16:.1f},0 {-sx*20:.1f},{-sy*13:.1f}" '
                f'fill="none" stroke="{PALETTE["gold"]}" stroke-width="1.3" opacity="0.85"/>'
                f'<circle cx="{px - sx*21:.1f}" cy="{py - sy*14:.1f}" r="2.2" fill="{PALETTE["gold"]}"/>'
            )

    return f"""
    <g transform="translate({cx:.2f},{cy:.2f})">
      <path d="{sc}" transform="translate(3,5)" fill="#071F16" opacity="0.38"/>
      <path d="{sc}" fill="{PALETTE['cream']}" stroke="{PALETTE['gold']}" stroke-width="3.0"/>
      <path d="{sc}" transform="scale(0.942)" fill="none" stroke="{PALETTE['gold_dark']}" stroke-width="1.2" opacity="0.78"/>
      {''.join(scrolls)}
      {draw_star(0, -hh + 22, r=7.5, points=8, color=PALETTE['gold'])}
      {draw_star(0, hh - 22, r=7.0, points=8, color=PALETTE['gold'])}

      <!-- Bombay Sweet Shop signature 3-ribbon crest -->
      <g transform="translate(0, -32)">
        <g transform="translate(-112, 6) rotate(-7)">
          <path d="M -58,-18 L 48,-21 L 44,20 L -54,18 L -45,0 Z"
                fill="#1D2B24" stroke="{PALETTE['gold']}" stroke-width="2.2" stroke-linejoin="round"/>
          <text x="2" y="5.5" text-anchor="middle" font-family="DIN Condensed, Copperplate, Futura, sans-serif"
                font-weight="bold" font-size="20" letter-spacing="1.4" fill="{PALETTE['cream']}">BOMBAY</text>
        </g>
        <g transform="translate(112, 6) rotate(7)">
          <path d="M -48,-21 L 58,-18 L 45,0 L 54,18 L -44,20 Z"
                fill="#1D2B24" stroke="{PALETTE['gold']}" stroke-width="2.2" stroke-linejoin="round"/>
          <text x="-2" y="5.5" text-anchor="middle" font-family="DIN Condensed, Copperplate, Futura, sans-serif"
                font-weight="bold" font-size="20" letter-spacing="1.4" fill="{PALETTE['cream']}">SHOP</text>
        </g>
        <path d="M -68,-28 Q 0,-42 68,-28 L 59,24 Q 0,34 -59,24 Z"
              fill="#23372D" stroke="{PALETTE['gold_light']}" stroke-width="2.8" stroke-linejoin="round"/>
        <path d="M -62,-23 Q 0,-36 62,-23 L 54,19 Q 0,28 -54,19 Z"
              fill="none" stroke="{PALETTE['gold_dark']}" stroke-width="1.0" opacity="0.8"/>
        <text x="0" y="9" text-anchor="middle" font-family="SuperClarendon, Rockwell, Georgia, serif"
              font-weight="bold" font-size="29" letter-spacing="1.2" fill="{PALETTE['cream']}">SWEET</text>
      </g>

      <text x="0" y="34" text-anchor="middle" font-family="Optima, Didot, Georgia, serif"
            font-weight="bold" font-size="19" letter-spacing="4.8" fill="{PALETTE['ink_dark']}">BOMBAY SWEET SHOP</text>
      <line x1="-112" y1="47" x2="112" y2="47" stroke="{PALETTE['gold']}" stroke-width="1.0" opacity="0.75"/>
      <text x="0" y="67" text-anchor="middle" font-family="Didot, Bodoni 72, Georgia, serif"
            font-size="11" letter-spacing="2.6" fill="{PALETTE['crimson_dark']}">LIMITED EDITION CHRISTMAS HAMPER</text>
    </g>"""


def draw_personal_keepsake_seal(cx, cy, s=1.0):
    """Memorable personal-touch unboxing keepsake medallion inside the open lid."""
    return f"""
    <g transform="translate({cx:.2f},{cy:.2f}) scale({s:.3f})">
      <circle cx="2" cy="4" r="106" fill="#061D14" opacity="0.35"/>
      <circle cx="0" cy="0" r="106" fill="{PALETTE['cream']}" stroke="{PALETTE['gold']}" stroke-width="3.2"/>
      <circle cx="0" cy="0" r="97" fill="none" stroke="{PALETTE['gold_dark']}" stroke-width="1.2" stroke-dasharray="3,3"/>
      <circle cx="0" cy="0" r="91" fill="none" stroke="{PALETTE['gold']}" stroke-width="0.9"/>
      {draw_star(0, -76, 8, 8, PALETTE['gold'])}
      <text x="0" y="-50" text-anchor="middle" font-family="Optima, Georgia, serif" font-weight="bold"
            font-size="11.5" letter-spacing="2.2" fill="{PALETTE['crimson_dark']}">HANDMADE IN BOMBAY</text>
      <text x="0" y="-33" text-anchor="middle" font-family="Didot, Georgia, serif" font-style="italic"
            font-size="11" fill="#6F5633">Crafted with Warmth &amp; Mithai Magic</text>
      <line x1="-68" y1="-22" x2="68" y2="-22" stroke="{PALETTE['gold']}" stroke-width="1.0" opacity="0.7"/>
      <text x="-66" y="-2" font-family="Optima, Helvetica, sans-serif" font-size="9.5" letter-spacing="1.2" fill="#5E4A32">PACKED FOR:</text>
      <line x1="-4" y1="0" x2="68" y2="0" stroke="#B79B6B" stroke-width="1.0" stroke-dasharray="2,2"/>
      <text x="-66" y="21" font-family="Optima, Helvetica, sans-serif" font-size="9.5" letter-spacing="1.2" fill="#5E4A32">WITH LOVE:</text>
      <line x1="-6" y1="23" x2="68" y2="23" stroke="#B79B6B" stroke-width="1.0" stroke-dasharray="2,2"/>
      <line x1="-64" y1="38" x2="64" y2="38" stroke="{PALETTE['gold']}" stroke-width="1.0" opacity="0.7"/>
      <!-- Embossed wax seal emblem -->
      <circle cx="0" cy="60" r="15" fill="{PALETTE['crimson']}" stroke="{PALETTE['gold_light']}" stroke-width="1.6"/>
      <text x="0" y="64" text-anchor="middle" font-family="SuperClarendon, Georgia, serif" font-weight="bold"
            font-size="10.5" fill="{PALETTE['cream']}">BSS</text>
      <text x="0" y="85" text-anchor="middle" font-family="Optima, sans-serif" font-size="8.5" letter-spacing="1.4" fill="#7D623C">LIMITED EDITION • 2026</text>
    </g>"""


def draw_mithai_tasting_liner(x, y, w, h):
    """Secret surprise printed on emerald base floor under the tray."""
    items = []
    for idx, (code, name) in enumerate(MITHAI_MENU):
        col = idx % 2
        row = idx // 2
        ix = x + 30 + col * (w / 2.0 - 15)
        iy = y + 66 + row * 24
        items.append(
            f'<text x="{ix:.1f}" y="{iy:.1f}" font-family="Optima, Helvetica, sans-serif" font-size="10.5" fill="{PALETTE["gold_light"]}">'
            f'<tspan font-weight="bold">{code}</tspan>  •  {name}</text>'
        )
    return f"""
    <g>
      <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{PALETTE['emerald']}"/>
      <rect x="{x+12:.1f}" y="{y+12:.1f}" width="{w-24:.1f}" height="{h-24:.1f}" fill="none" stroke="{PALETTE['gold']}" stroke-width="1.2" opacity="0.65"/>
      <text x="{x+w/2:.1f}" y="{y+34:.1f}" text-anchor="middle" font-family="Didot, Georgia, serif" font-weight="bold"
            font-size="13" letter-spacing="2.4" fill="{PALETTE['gold_light']}">THE 10-SWEET FESTIVE TASTING MAP</text>
      <line x1="{x+48:.1f}" y1="{y+44:.1f}" x2="{x+w-48:.1f}" y2="{y+44:.1f}" stroke="{PALETTE['gold']}" stroke-width="0.9" opacity="0.6"/>
      {''.join(items)}
      <text x="{x+w/2:.1f}" y="{y+h-30:.1f}" text-anchor="middle" font-family="Didot, Georgia, serif" font-style="italic"
            font-size="9.0" fill="{PALETTE['cream_warm']}" opacity="0.9">
        Keepsake Note: Repurpose this emerald box to treasure letters,
      </text>
      <text x="{x+w/2:.1f}" y="{y+h-18:.1f}" text-anchor="middle" font-family="Didot, Georgia, serif" font-style="italic"
            font-size="9.0" fill="{PALETTE['cream_warm']}" opacity="0.9">
        spices &amp; holiday memories long after the sweets are shared.
      </text>
    </g>"""


def build_shared_defs():
    return """
    <defs>
      <linearGradient id="grad-studio-bg" x1="0%" y1="0%" x2="80%" y2="100%">
        <stop offset="0%" stop-color="#F6EFE3"/>
        <stop offset="55%" stop-color="#EFE4D2"/>
        <stop offset="100%" stop-color="#E2D3BC"/>
      </linearGradient>
      <radialGradient id="grad-emerald-lid" cx="50%" cy="48%" r="62%">
        <stop offset="0%" stop-color="#1E5F47"/>
        <stop offset="55%" stop-color="#144734"/>
        <stop offset="100%" stop-color="#0C2D21"/>
      </radialGradient>
      <radialGradient id="grad-pomegranate" cx="35%" cy="30%" r="68%">
        <stop offset="0%" stop-color="#EB5D62"/>
        <stop offset="48%" stop-color="#BA2130"/>
        <stop offset="100%" stop-color="#760F19"/>
      </radialGradient>
      <linearGradient id="grad-almond" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#DFA866"/>
        <stop offset="58%" stop-color="#BD7C3B"/>
        <stop offset="100%" stop-color="#874F1C"/>
      </linearGradient>
      <linearGradient id="grad-ribbon-swirl" x1="0%" y1="0%" x2="100%" y2="25%">
        <stop offset="0%" stop-color="#9A1F28"/>
        <stop offset="36%" stop-color="#DF524F"/>
        <stop offset="70%" stop-color="#B72D35"/>
        <stop offset="100%" stop-color="#E6695E"/>
      </linearGradient>
      <linearGradient id="grad-satin-wrap" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#E25E55"/>
        <stop offset="18%" stop-color="#DF544D"/>
        <stop offset="22%" stop-color="#9E1E28"/>
        <stop offset="78%" stop-color="#921A23"/>
        <stop offset="82%" stop-color="#DF544D"/>
        <stop offset="100%" stop-color="#C93B3F"/>
      </linearGradient>
      <linearGradient id="grad-box-left" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#CE454A"/>
        <stop offset="100%" stop-color="#AC2830"/>
      </linearGradient>
      <linearGradient id="grad-box-right" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#A92931"/>
        <stop offset="100%" stop-color="#821921"/>
      </linearGradient>
      <filter id="soft-blur" x="-25%" y="-25%" width="150%" height="150%">
        <feGaussianBlur stdDeviation="14"/>
      </filter>
      <filter id="shadow-blur" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="9"/>
      </filter>
    </defs>"""


def build_lid_artwork_layers(w=900, h=650, include_plaque=True, include_keepsake=False):
    """Return modular Inkscape-layered artwork matching the photo's wreath & botanical style."""
    bg_layer = f"""
    <g inkscape:groupmode="layer" inkscape:label="Lid Background &amp; Border">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#grad-emerald-lid)"/>
      <rect x="18" y="18" width="{w-36}" height="{h-36}" fill="none" stroke="{PALETTE['gold']}" stroke-width="1.5" opacity="0.58"/>
      <rect x="25" y="25" width="{w-50}" height="{h-50}" fill="none" stroke="{PALETTE['gold_light']}" stroke-width="0.7" opacity="0.38"/>
    </g>"""

    # Twisting dual-tone garland ribbon (underside crimson fold + coral face)
    ribbon_layer = """
    <g inkscape:groupmode="layer" inkscape:label="Flowing Twisting Ribbons">
      <!-- Underside darker crimson shadow loops -->
      <path d="M 38,260 C 92,188 148,132 225,112 C 308,90 380,104 452,66
               L 452,85 C 380,122 308,108 228,129 C 155,149 102,200 50,270 Z"
            fill="#8D1922"/>
      <path d="M 448,66 C 535,112 605,70 688,82 C 772,94 824,142 868,205
               L 852,208 L 856,222 C 814,160 765,112 685,100 C 605,89 535,130 448,85 Z"
            fill="#8D1922"/>
      <!-- Brighter coral top ribbon face sweeping over top arch -->
      <path d="M 34,252 C 98,175 162,115 245,98 C 345,78 410,108 468,68 C 540,102 612,62 695,78 C 778,94 830,145 874,210
               L 855,204 L 864,220 C 820,156 770,110 692,94 C 612,79 540,118 468,85 C 408,125 342,95 248,114 C 168,131 108,187 48,262
               L 47,246 Z"
            fill="url(#grad-ribbon-swirl)" stroke="#6C1018" stroke-width="0.9"/>
      <path d="M 46,248 C 108,174 168,118 248,102 C 345,83 410,112 468,74 C 540,107 612,68 694,83 C 774,98 824,148 866,210"
            fill="none" stroke="#F6A297" stroke-width="1.6" opacity="0.65"/>

      <!-- Bottom twisting garland ribbon sweeping left -> bottom -> right -->
      <path d="M 38,425 C 110,515 215,578 345,550 C 445,528 548,578 672,542 C 765,515 828,452 870,382
               L 854,388 L 859,372 C 816,440 755,498 668,524 C 546,559 442,509 342,531 C 218,558 120,498 52,414
               L 51,430 Z"
            fill="url(#grad-ribbon-swirl)" stroke="#6C1018" stroke-width="0.9"/>
      <path d="M 50,420 C 118,504 218,564 344,537 C 444,516 546,566 670,530 C 760,504 820,444 861,378"
            fill="none" stroke="#F6A297" stroke-width="1.6" opacity="0.65"/>
    </g>"""

    motifs = [
        # Holly clusters matching photo wreath
        draw_holly_cluster(98, 305, s=1.22, rot=-35),
        draw_holly_cluster(262, 108, s=1.18, rot=18),
        draw_holly_cluster(622, 104, s=1.16, rot=-20),
        draw_holly_cluster(806, 295, s=1.20, rot=42),
        draw_holly_cluster(268, 545, s=1.22, rot=-15),
        draw_holly_cluster(622, 546, s=1.18, rot=24),
        draw_holly_cluster(108, 520, s=0.96, rot=-60, leaf_count=2),
        draw_holly_cluster(804, 108, s=0.94, rot=65, leaf_count=2),
        # Whole folk-botanical pomegranates (matching reference photo)
        draw_pomegranate(145, 148, s=1.32, rot=-16),
        draw_pomegranate(758, 152, s=1.26, rot=18),
        draw_pomegranate(754, 498, s=1.30, rot=-14),
        # 3D Tilted orange wedges
        draw_orange_slice(148, 456, s=1.28, rot=-28, half=True),
        draw_orange_slice(452, 74, s=0.98, rot=10, half=True),
        draw_orange_slice(808, 392, s=1.12, rot=20, half=False),
        # Prominent grooved almonds + pistachios + berry buds
        draw_almond(76, 185, s=1.08, rot=-32),
        draw_almond(188, 565, s=1.14, rot=45),
        draw_almond(834, 210, s=1.04, rot=28),
        draw_almond(695, 578, s=1.12, rot=-22),
        draw_pistachio(215, 212, s=1.0, rot=22),
        draw_pistachio(695, 222, s=1.0, rot=-35),
        draw_pistachio(184, 366, s=0.95, rot=60),
        draw_pistachio(715, 422, s=0.98, rot=12),
        draw_berry_bud_sprig(345, 565, s=1.05, rot=12),
        draw_berry_bud_sprig(542, 86, s=1.0, rot=175),
    ]
    if not include_plaque and not include_keepsake:
        motifs += [
            draw_pomegranate(450, 325, s=1.15, rot=8),
            draw_holly_cluster(375, 335, s=1.05, rot=-45),
            draw_holly_cluster(525, 320, s=1.05, rot=40),
            draw_orange_slice(455, 435, s=1.05, rot=-10, half=True),
        ]

    botanical_layer = (
        '<g inkscape:groupmode="layer" inkscape:label="Botanicals &amp; Mithai Elements">'
        + "".join(motifs)
        + "</g>"
    )

    stars_coords = [
        (355, 118, 16, 8), (560, 122, 14, 8), (118, 222, 11, 4), (795, 225, 13, 8),
        (88, 378, 15, 8), (822, 488, 14, 8), (455, 575, 16, 8), (155, 578, 10, 4),
        (728, 76, 10, 4), (200, 72, 12, 8), (528, 565, 11, 4), (315, 150, 8, 4),
        (595, 505, 9, 4), (255, 485, 9, 4), (662, 165, 9, 4),
    ]
    dots = [
        (312, 92), (390, 98), (508, 95), (675, 118), (745, 240),
        (162, 265), (96, 442), (315, 572), (578, 572), (765, 435),
        (215, 148), (695, 495), (415, 560), (495, 115),
    ]
    stars_svg = "".join(draw_star(x, y, r, pts, PALETTE["gold_light"], rot=x % 25) for x, y, r, pts in stars_coords)
    dots_svg = "".join(f'<circle cx="{dx}" cy="{dy}" r="2.5" fill="{PALETTE["gold_light"]}" opacity="0.85"/>' for dx, dy in dots)
    stars_layer = (
        '<g inkscape:groupmode="layer" inkscape:label="Gold Stars &amp; Sparkles">'
        + stars_svg + dots_svg + "</g>"
    )

    center_layer = ""
    if include_plaque:
        center_layer = (
            '<g inkscape:groupmode="layer" inkscape:label="Brand Plaque &amp; Typography">'
            + draw_brand_plaque(w / 2.0, h / 2.0, w=452, h=278)
            + "</g>"
        )
    elif include_keepsake:
        center_layer = (
            '<g inkscape:groupmode="layer" inkscape:label="Personal Keepsake Seal">'
            + draw_personal_keepsake_seal(w / 2.0, h / 2.0, s=1.08)
            + "</g>"
        )

    return bg_layer + ribbon_layer + botanical_layer + stars_layer + center_layer


def draw_mithai_cell(p0, px, py, col, row, cw, ch):
    """Draw realistic 3D vector Indian mithai piece matching all 10 sweets in the photo."""
    pad_u, pad_v = 0.014, 0.018
    cx0 = map_uv(p0, px, py, col * cw + pad_u, row * ch + pad_v)
    cx_u = map_uv(p0, px, py, (col + 1) * cw - pad_u, row * ch + pad_v)
    cx_v = map_uv(p0, px, py, col * cw + pad_u, (row + 1) * ch - pad_v)
    cell_mat = affine_matrix(cx0, cx_u, cx_v, 100.0, 100.0)

    sweets = {
        (0, 0): ("#F0E3CA", "#D9C39D", "#C2A579", "kaju"),
        (0, 1): ("#DED7AE", "#C0B782", "#A49964", "pista"),
        (0, 2): ("#9C5E2D", "#7A421A", "#5C2F10", "walnut"),
        (0, 3): ("#EB9D24", "#C97A12", "#A35D09", "besan"),
        (1, 0): ("#F09A1F", "#CE760E", "#A95A07", "anise"),
        (1, 1): ("#C28844", "#9E662B", "#7A4A1B", "doda"),
        (1, 2): ("#D48B36", "#AE651E", "#8A4A10", "almond_cluster"),
        (1, 3): ("#DA9B48", "#B37425", "#8B5413", "peanut_chikki"),
        (2, 0): ("#C68342", "#9E5E24", "#7C4514", "sesame"),
        (2, 1): ("#3D221A", "#2B150F", "#1B0B07", "choco_rose"),
    }
    top_c, front_c, side_c, style = sweets[(row, col)]

    extra = ""
    if style == "kaju":
        extra = (
            '<ellipse cx="44" cy="40" rx="7" ry="2.5" transform="rotate(-25 44 40)" fill="#7EA646"/>'
            '<ellipse cx="56" cy="46" rx="6" ry="2.2" transform="rotate(32 56 46)" fill="#8DB852"/>'
            '<ellipse cx="48" cy="34" rx="5" ry="2" transform="rotate(15 48 34)" fill="#6C9238"/>'
            '<path d="M 38,44 L 62,38" stroke="#E2C370" stroke-width="1.2" opacity="0.7"/>'
        )
    elif style == "pista":
        extra = "".join(
            f'<ellipse cx="{x}" cy="{y}" rx="6.5" ry="3.2" transform="rotate({r} {x} {y})" fill="{c}"/>'
            for x, y, r, c in [
                (35, 30, 25, "#729B39"), (60, 28, -30, "#91BC54"), (48, 43, 10, "#5E862B"),
                (36, 50, -20, "#8CB44D"), (64, 48, 40, "#6E9536"), (52, 23, 5, "#DF8B9E"),
            ]
        )
    elif style == "walnut":
        extra = "".join(
            f'<ellipse cx="{x}" cy="{y}" rx="5.5" ry="2.6" transform="rotate({r} {x} {y})" fill="#84AD48"/>'
            for x, y, r in [(40, 33, -18), (58, 44, 25), (46, 51, 5)]
        ) + '<circle cx="38" cy="44" r="4" fill="#B57540" opacity="0.6"/>'
    elif style == "besan":
        extra = "".join(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="0.75"/>'
            for x, y, r, c in [
                (34, 30, 2.5, "#F9C85C"), (55, 34, 2.8, "#C66D0D"), (46, 48, 2.5, "#F7C558"),
                (63, 46, 2.2, "#B85E0B"), (44, 28, 2.0, "#87AE4B"),
            ]
        )
    elif style == "anise":
        # Whole 8-petal star anise matching photo row 2 col 1
        petals = "".join(
            f'<g transform="translate(50,38) rotate({i*45})"><path d="M 0,0 C 3,-5 3,-13 0,-16 C -3,-13 -3,-5 0,0 Z" fill="#7D320F"/></g>'
            for i in range(8)
        )
        extra = petals + '<circle cx="50" cy="38" r="2.8" fill="#B55B24"/>'
    elif style == "doda":
        extra = "".join(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
            for x, y, r, c in [(36, 34, 3.2, "#DFB67E"), (58, 32, 3.5, "#87AB46"), (49, 46, 3, "#E3BE8B")]
        )
    elif style == "almond_cluster":
        almonds = "".join(
            f'<ellipse cx="{x}" cy="{y}" rx="9" ry="5.5" transform="rotate({r} {x} {y})" fill="{c}" stroke="#784212" stroke-width="0.9"/>'
            for x, y, r, c in [
                (34, 32, -25, "#E0A45A"), (54, 26, 18, "#D49042"), (68, 34, 45, "#E4AC62"),
                (40, 46, 15, "#C88235"), (60, 46, -32, "#DF9E52"), (48, 36, -5, "#ECB86E"),
            ]
        )
        extra = '<polygon points="22,52 28,22 76,22 72,52" fill="#C47824" opacity="0.85"/>' + almonds
    elif style == "peanut_chikki":
        extra = "".join(
            f'<ellipse cx="{x}" cy="{y}" rx="6.5" ry="4.0" transform="rotate({r} {x} {y})" fill="{c}" stroke="#875017" stroke-width="0.7"/>'
            for x, y, r, c in [
                (35, 30, 15, "#F3D399"), (55, 27, -22, "#ECC37D"), (70, 33, 35, "#F4D9A6"),
                (42, 44, -15, "#E8BA6D"), (62, 45, 25, "#F2CE91"), (50, 36, 5, "#F7E1B8"),
            ]
        )
    elif style == "sesame":
        seeds = "".join(
            f'<ellipse cx="{26 + (i * 19) % 52}" cy="{22 + (i * 17) % 30}" rx="3.2" ry="1.6" '
            f'transform="rotate({(i*47)%180} {26+(i*19)%52} {22+(i*17)%30})" fill="#F6EAC9"/>'
            for i in range(36)
        ) + '<ellipse cx="48" cy="36" rx="7" ry="3.2" transform="rotate(-18 48 36)" fill="#E4BA7B"/>'
        extra = seeds
    elif style == "choco_rose":
        # Fluted bronze-gold cup + dark ganache + magenta rose petals (matching photo!)
        extra = (
            '<path d="M 13,56 L 16,84 L 84,84 L 87,56 Z" fill="#8C6726" opacity="0.9"/>'
            '<path d="M 16,58 L 19,82 M 26,58 L 28,82 M 36,58 L 37,82 M 46,58 L 46,82 M 56,58 L 55,82 M 66,58 L 64,82 M 76,58 L 73,82" '
            'stroke="#C99E46" stroke-width="1.3" opacity="0.7"/>'
            '<ellipse cx="42" cy="34" rx="6" ry="3.5" transform="rotate(-25 42 34)" fill="#DC4A7E"/>'
            '<ellipse cx="58" cy="42" rx="5.5" ry="3" transform="rotate(35 58 42)" fill="#E96D9B"/>'
            '<ellipse cx="48" cy="46" rx="4" ry="2" fill="#82AD46"/>'
        )

    prism = f"""
      <polygon points="18,72 86,72 86,86 18,86" fill="#0B0605" opacity="0.45"/>
      <polygon points="16,58 80,58 80,82 16,82" fill="{front_c}"/>
      <polygon points="80,58 88,44 88,68 80,82" fill="{side_c}"/>
      <polygon points="16,58 24,18 88,18 80,58" fill="{top_c}" stroke="#FFF4DF" stroke-width="0.7" stroke-opacity="0.35"/>
      {extra}
    """
    return f'<g transform="{cell_mat}">{prism}</g>'


def generate_hero_mockup_svg():
    """Create the studio presentation hero artwork matching the photo + personal keepsake seal."""
    W, H = 1200, 1560
    b_tl, b_tr = (150, 515), (700, 385)
    b_bl, b_br = (300, 755), (850, 625)
    b_depth = (4, 108)
    b_bl_bot = (b_bl[0] + b_depth[0], b_bl[1] + b_depth[1])
    b_br_bot = (b_br[0] + b_depth[0], b_br[1] + b_depth[1])
    b_tl_bot = (b_tl[0] + b_depth[0], b_tl[1] + b_depth[1])

    l_tl, l_tr = (85, 185), (635, 55)
    inner_lid_mat = affine_matrix(l_tl, l_tr, b_tl, 900.0, 650.0)

    t_tl, t_tr = (335, 295), (915, 200)
    t_bl, t_br = (445, 645), (1025, 550)
    t_depth = (4, 72)
    t_bl_bot = (t_bl[0] + t_depth[0], t_bl[1] + t_depth[1])
    t_br_bot = (t_br[0] + t_depth[0], t_br[1] + t_depth[1])
    t_tl_bot = (t_tl[0] + t_depth[0], t_tl[1] + t_depth[1])

    tw_tl = map_uv(t_tl, t_tr, t_bl, 0.032, 0.048)
    tw_tr = map_uv(t_tl, t_tr, t_bl, 0.968, 0.048)
    tw_bl = map_uv(t_tl, t_tr, t_bl, 0.032, 0.952)
    tw_br = map_uv(t_tl, t_tr, t_bl, 0.968, 0.952)

    f_tl, f_tr = (150, 955), (870, 775)
    f_bl, f_br = (355, 1365), (1075, 1185)
    lid_skirt = (4, 48)
    base_drop = (7, 132)
    f_tl_sk = (f_tl[0] + lid_skirt[0], f_tl[1] + lid_skirt[1])
    f_bl_sk = (f_bl[0] + lid_skirt[0], f_bl[1] + lid_skirt[1])
    f_br_sk = (f_br[0] + lid_skirt[0], f_br[1] + lid_skirt[1])
    f_tl_bot = (f_tl_sk[0] + base_drop[0], f_tl_sk[1] + base_drop[1])
    f_bl_bot = (f_bl_sk[0] + base_drop[0], f_bl_sk[1] + base_drop[1])
    f_br_bot = (f_br_sk[0] + base_drop[0], f_br_sk[1] + base_drop[1])

    hero_lid_mat = affine_matrix(f_tl, f_tr, f_bl, 900.0, 650.0)

    backdrop_layer = f"""
    <g inkscape:groupmode="layer" inkscape:label="Studio Backdrop &amp; Shadows">
      <rect width="{W}" height="{H}" fill="url(#grad-studio-bg)"/>
      <g filter="url(#soft-blur)" opacity="0.22" fill="#9E896D">
        <ellipse cx="75" cy="700" rx="180" ry="70" transform="rotate(-24 75 700)"/>
        <ellipse cx="140" cy="860" rx="220" ry="60" transform="rotate(-18 140 860)"/>
        <ellipse cx="60" cy="1080" rx="170" ry="75" transform="rotate(-28 60 1080)"/>
        <ellipse cx="990" cy="480" rx="210" ry="70" transform="rotate(-32 990 480)"/>
      </g>
      <polygon points="{b_tl_bot[0]-22},{b_tl_bot[1]+10} {b_bl_bot[0]-15},{b_bl_bot[1]+26} {b_br_bot[0]+28},{b_br_bot[1]+16} {b_tr[0]+35},{b_tr[1]+98}"
               fill="#5A4632" opacity="0.24" filter="url(#shadow-blur)"/>
      <polygon points="{f_tl_bot[0]-24},{f_tl_bot[1]+8} {f_bl_bot[0]-16},{f_bl_bot[1]+28} {f_br_bot[0]+32},{f_br_bot[1]+16} {f_tr[0]+25},{f_tr[1]+175}"
               fill="#4A3826" opacity="0.28" filter="url(#shadow-blur)"/>
      <g fill="#C68736" opacity="0.8">
        <circle cx="110" cy="1275" r="3.2"/><circle cx="132" cy="1310" r="2.2"/><circle cx="95" cy="1328" r="2.8"/>
        <circle cx="1065" cy="835" r="3.1"/><circle cx="1098" cy="852" r="2.0"/><circle cx="1125" cy="825" r="2.6"/>
        <circle cx="1115" cy="942" r="2.4"/><circle cx="1088" cy="968" r="3.0"/><circle cx="1142" cy="960" r="1.9"/>
      </g>
    </g>"""

    lid_rim_l = (l_tl[0] - 11, l_tl[1] - 4)
    lid_rim_t = (l_tr[0] - 6, l_tr[1] - 11)
    lid_rim_tl = (l_tl[0] - 11, l_tl[1] - 11)
    b_tl_rim = (b_tl[0] - 11, b_tl[1] + 2)

    rear_box_layer = f"""
    <g inkscape:groupmode="layer" inkscape:label="Rear Open Hamper Box">
      <polygon points="{poly_pts([lid_rim_tl, lid_rim_t, l_tr, l_tl])}" fill="{PALETTE['coral']}"/>
      <polygon points="{poly_pts([lid_rim_tl, l_tl, b_tl, b_tl_rim])}" fill="{PALETTE['crimson']}"/>
      <clipPath id="clip-rear-inner-lid">
        <polygon points="{poly_pts([l_tl, l_tr, b_tr, b_tl])}"/>
      </clipPath>
      <g clip-path="url(#clip-rear-inner-lid)">
        <g transform="{inner_lid_mat}">
          {build_lid_artwork_layers(900, 650, include_plaque=False, include_keepsake=True)}
        </g>
      </g>
      <polygon points="{poly_pts([l_tl, l_tr, b_tr, b_tl])}" fill="none" stroke="{PALETTE['crimson_dark']}" stroke-width="2"/>
      <polygon points="{poly_pts([b_tl, b_bl, b_bl_bot, b_tl_bot])}" fill="url(#grad-box-left)"/>
      <polygon points="{poly_pts([b_bl, b_br, b_br_bot, b_bl_bot])}" fill="url(#grad-box-right)"/>
      <g opacity="0.44">
        {draw_holly_cluster(188, 608, 0.72, 22)}
        {draw_pomegranate(240, 725, 0.70, -14)}
        {draw_star(195, 675, 8, 8, PALETTE['gold_light'])}
        {draw_star(268, 672, 7, 8, PALETTE['gold_light'])}
      </g>
      <polygon points="{poly_pts([b_tl, b_tr, b_br, b_bl])}" fill="{PALETTE['emerald_dark']}"/>
      <polygon points="{poly_pts([b_tl, b_tr, (b_tr[0]+18, b_tr[1]+68), (b_tl[0]+18, b_tl[1]+68)])}" fill="#082017"/>
      <polygon points="{poly_pts([b_tl, (b_tl[0]+18, b_tl[1]+68), (b_bl[0]+18, b_bl[1]-8), b_bl])}" fill="#0C2A1F"/>
      <polygon points="{poly_pts([(b_tl[0]+18, b_tl[1]+68), (b_tr[0]-10, b_tr[1]+60), (b_br[0]-16, b_br[1]-12), (b_bl[0]+18, b_bl[1]-8)])}"
               fill="{PALETTE['emerald']}"/>
      <polygon points="{poly_pts([b_tl, b_tr, b_br, b_bl])}" fill="none" stroke="{PALETTE['coral']}" stroke-width="7"/>
      <polygon points="365,675 840,585 815,645 345,735" fill="#05130D" opacity="0.45" filter="url(#shadow-blur)"/>
    </g>"""

    tray_cells_svg = [f'<polygon points="{poly_pts([tw_tl, tw_tr, tw_br, tw_bl])}" fill="#281D19"/>']
    for r in range(3):
        for c in range(4):
            if r == 2 and c in (2, 3):
                continue
            tray_cells_svg.append(draw_mithai_cell(tw_tl, tw_tr, tw_bl, c, r, 1.0 / 4.0, 1.0 / 3.0))

    gc_tl = map_uv(tw_tl, tw_tr, tw_bl, 0.515, 0.695)
    gc_tr = map_uv(tw_tl, tw_tr, tw_bl, 0.985, 0.695)
    gc_bl = map_uv(tw_tl, tw_tr, tw_bl, 0.515, 0.975)
    gc_mat = affine_matrix(gc_tl, gc_tr, gc_bl, 260.0, 120.0)
    greeting_card_svg = f"""
    <g transform="{gc_mat}">
      <rect x="0" y="0" width="260" height="120" rx="4" fill="#0F0907" opacity="0.35" transform="translate(3,4)"/>
      <rect x="0" y="0" width="260" height="120" rx="4" fill="{PALETTE['cream']}" stroke="{PALETTE['gold']}" stroke-width="3.5"/>
      <rect x="9" y="9" width="242" height="102" fill="none" stroke="{PALETTE['gold_dark']}" stroke-width="1" opacity="0.55"/>
      {draw_star(22, 22, 7, 8, PALETTE['gold'])} {draw_star(238, 22, 7, 8, PALETTE['gold'])}
      {draw_star(22, 98, 7, 8, PALETTE['gold'])} {draw_star(238, 98, 7, 8, PALETTE['gold'])}
      <text x="130" y="54" text-anchor="middle" font-family="Didot, Georgia, serif" font-size="13" letter-spacing="2.4" fill="#7D6238">SEASON'S SWEETINGS</text>
      <text x="130" y="75" text-anchor="middle" font-family="Optima, Helvetica, sans-serif" font-size="9.5" letter-spacing="1.6" fill="#9E8255">SHARE THE MITHAI MAGIC</text>
      <circle cx="130" cy="96" r="8" fill="{PALETTE['crimson']}"/>
      <text x="130" y="99" text-anchor="middle" font-family="SuperClarendon, Georgia, serif" font-size="6.5" fill="{PALETTE['cream']}">BSS</text>
    </g>"""
    tray_cells_svg.append(greeting_card_svg)

    dividers = []
    for c in (1, 2, 3):
        u_pos = c / 4.0
        v_end = 0.667 if c == 3 else 1.0
        p_top = map_uv(tw_tl, tw_tr, tw_bl, u_pos, 0.0)
        p_bot = map_uv(tw_tl, tw_tr, tw_bl, u_pos, v_end)
        dividers.append(
            f'<line x1="{p_top[0]:.1f}" y1="{p_top[1]:.1f}" x2="{p_bot[0]:.1f}" y2="{p_bot[1]:.1f}" '
            f'stroke="{PALETTE["gold"]}" stroke-width="4.5" stroke-linecap="round"/>'
        )
    for r in (1, 2):
        v_pos = r / 3.0
        p_l = map_uv(tw_tl, tw_tr, tw_bl, 0.0, v_pos)
        p_r = map_uv(tw_tl, tw_tr, tw_bl, 1.0, v_pos)
        dividers.append(
            f'<line x1="{p_l[0]:.1f}" y1="{p_l[1]:.1f}" x2="{p_r[0]:.1f}" y2="{p_r[1]:.1f}" '
            f'stroke="{PALETTE["gold_light"]}" stroke-width="4.8" stroke-linecap="round"/>'
        )

    tray_layer = f"""
    <g inkscape:groupmode="layer" inkscape:label="Elevated Mithai Tray">
      <polygon points="{poly_pts([t_tl, t_bl, t_bl_bot, t_tl_bot])}" fill="url(#grad-box-left)"/>
      <polygon points="{poly_pts([t_bl, t_br, t_br_bot, t_bl_bot])}" fill="url(#grad-box-right)"/>
      <polygon points="{poly_pts([t_tl, t_tr, t_br, t_bl])}" fill="{PALETTE['coral']}"/>
      {''.join(tray_cells_svg)}
      {''.join(dividers)}
      <polygon points="{poly_pts([tw_tl, tw_tr, tw_br, tw_bl])}" fill="none" stroke="{PALETTE['crimson_dark']}" stroke-width="2.2"/>
    </g>"""

    sk_left_mat = affine_matrix(f_tl, f_bl, f_tl_sk, 900.0, 62.0)
    sk_right_mat = affine_matrix(f_bl, f_br, f_bl_sk, 900.0, 62.0)

    fg_box_layer = f"""
    <g inkscape:groupmode="layer" inkscape:label="Foreground Closed Hamper Box">
      <polygon points="{poly_pts([f_tl_sk, f_bl_sk, f_bl_bot, f_tl_bot])}" fill="url(#grad-box-left)"/>
      <polygon points="{poly_pts([f_bl_sk, f_br_sk, f_br_bot, f_bl_bot])}" fill="url(#grad-box-right)"/>
      <g opacity="0.48">
        {draw_holly_cluster(228, 1145, 0.80, 18)}
        {draw_orange_slice(312, 1315, 0.78, -20, half=True)}
        {draw_star(205, 1070, 8, 8, PALETTE['gold_light'])}
        {draw_star(282, 1235, 9, 8, PALETTE['gold_light'])}
        {draw_star(720, 1345, 9, 8, PALETTE['gold_light'])}
      </g>

      <clipPath id="clip-fg-sk-left"><polygon points="{poly_pts([f_tl, f_bl, f_bl_sk, f_tl_sk])}"/></clipPath>
      <g clip-path="url(#clip-fg-sk-left)">
        <g transform="{sk_left_mat}">
          <rect width="900" height="62" fill="{PALETTE['emerald']}"/>
          {draw_holly_cluster(170, 32, 0.65, 12)}
          {draw_pomegranate(360, 32, 0.62, -10)}
          {draw_orange_slice(620, 32, 0.62, 18)}
          {draw_holly_cluster(790, 32, 0.65, -20)}
          {draw_star(265, 30, 8, 8)} {draw_star(495, 32, 8, 8)}
        </g>
      </g>

      <clipPath id="clip-fg-sk-right"><polygon points="{poly_pts([f_bl, f_br, f_br_sk, f_bl_sk])}"/></clipPath>
      <g clip-path="url(#clip-fg-sk-right)">
        <g transform="{sk_right_mat}">
          <rect width="900" height="62" fill="#0F3628"/>
          {draw_orange_slice(190, 32, 0.64, -15, half=False)}
          {draw_holly_cluster(380, 32, 0.66, 8)}
          {draw_pomegranate(590, 32, 0.64, 12)}
          {draw_holly_cluster(775, 32, 0.64, -15)}
          {draw_star(290, 30, 8, 8)} {draw_star(485, 32, 8, 8)} {draw_star(680, 30, 8, 8)}
        </g>
      </g>

      <clipPath id="clip-fg-lid"><polygon points="{poly_pts([f_tl, f_tr, f_br, f_bl])}"/></clipPath>
      <g clip-path="url(#clip-fg-lid)">
        <g transform="{hero_lid_mat}">
          {build_lid_artwork_layers(900, 650, include_plaque=True)}
        </g>
      </g>
      <polyline points="{poly_pts([f_tl, f_bl, f_br, f_tr])}" fill="none" stroke="{PALETTE['gold']}" stroke-width="1.2" opacity="0.45"/>
      <line x1="{f_bl[0]}" y1="{f_bl[1]}" x2="{f_bl_sk[0]}" y2="{f_bl_sk[1]}" stroke="#092118" stroke-width="1.5"/>
    </g>"""

    rb_l_t = map_uv(f_tl, f_tr, f_bl, 0.0, 502, 900.0, 650.0)
    rb_l_b = map_uv(f_tl, f_tr, f_bl, 0.0, 554, 900.0, 650.0)
    rb_r_t = map_uv(f_tl, f_tr, f_bl, 900.0, 392, 900.0, 650.0)
    rb_r_b = map_uv(f_tl, f_tr, f_bl, 900.0, 444, 900.0, 650.0)

    rb_ls_t = (rb_l_t[0] + lid_skirt[0] + base_drop[0]*0.95, rb_l_t[1] + lid_skirt[1] + base_drop[1]*0.95)
    rb_ls_b = (rb_l_b[0] + lid_skirt[0] + base_drop[0]*0.95, rb_l_b[1] + lid_skirt[1] + base_drop[1]*0.95)
    rb_ls_m1 = (rb_l_t[0] + 3, rb_l_t[1] + 44)
    rb_ls_m2 = (rb_l_b[0] + 3, rb_l_b[1] + 44)

    bow_c = map_uv(f_tl, f_tr, f_bl, 225, 498, 900.0, 650.0)
    mc_tl = map_uv(f_tl, f_tr, f_bl, 505, 434, 900.0, 650.0)
    mc_tr = map_uv(f_tl, f_tr, f_bl, 775, 401, 900.0, 650.0)
    mc_bl = map_uv(f_tl, f_tr, f_bl, 505, 548, 900.0, 650.0)
    mc_mat = affine_matrix(mc_tl, mc_tr, mc_bl, 270.0, 118.0)

    tg_tl = map_uv(f_tl, f_tr, f_bl, 265, 508, 900.0, 650.0)
    tg_tr = map_uv(f_tl, f_tr, f_bl, 422, 534, 900.0, 650.0)
    tg_bl = map_uv(f_tl, f_tr, f_bl, 232, 616, 900.0, 650.0)
    tg_mat = affine_matrix(tg_tl, tg_tr, tg_bl, 160.0, 100.0)
    tg_eyelet = map_uv(tg_tl, tg_tr, tg_bl, 15.0, 50.0, 160.0, 100.0)

    ribbon_layer = f"""
    <g inkscape:groupmode="layer" inkscape:label="Gift Ribbon, Bow &amp; Tags">
      <polygon points="{poly_pts([(rb_l_t[0], rb_l_t[1]+5), (rb_r_t[0], rb_r_t[1]+5), (rb_r_b[0], rb_r_b[1]+7), (rb_l_b[0], rb_l_b[1]+7)])}"
               fill="#061911" opacity="0.38"/>
      <polygon points="{poly_pts([rb_l_t, rb_l_b, rb_ls_m2, rb_ls_m1])}" fill="#9D1F28"/>
      <polygon points="{poly_pts([rb_ls_m1, rb_ls_m2, rb_ls_b, rb_ls_t])}" fill="#7A141C"/>
      <polygon points="{poly_pts([rb_l_t, rb_r_t, rb_r_b, rb_l_b])}" fill="url(#grad-satin-wrap)"/>

      <g transform="{tg_mat}">
        <rect x="4" y="6" width="160" height="100" rx="5" fill="#061C13" opacity="0.35"/>
        <polygon points="0,12 18,0 160,0 160,100 18,100 0,88" fill="#EBDEC8" stroke="#CBB99B" stroke-width="1.8"/>
        <rect x="28" y="14" width="118" height="72" rx="3" fill="#FAF5EB" stroke="#DFD0B4" stroke-width="1"/>
        <circle cx="15" cy="50" r="4.5" fill="#7D6242"/>
      </g>
      <path d="M {tg_eyelet[0]:.1f},{tg_eyelet[1]:.1f} Q {bow_c[0]+18:.1f},{bow_c[1]+18:.1f} {bow_c[0]:.1f},{bow_c[1]+2:.1f}"
            fill="none" stroke="#DFCA9E" stroke-width="2.0" stroke-linecap="round"/>

      <!-- Coral-red printed message band card (botanical linework matching photo) -->
      <g transform="{mc_mat}">
        <rect x="4" y="6" width="270" height="118" rx="4" fill="#061A12" opacity="0.38"/>
        <rect x="0" y="0" width="270" height="118" rx="4" fill="{PALETTE['coral']}" stroke="#9E222A" stroke-width="2"/>
        <g stroke="#8F1D24" stroke-width="1.2" fill="none" opacity="0.55">
          <path d="M 10,20 Q 25,10 34,26 Q 18,34 10,20 Z M 260,20 Q 245,10 236,26 Q 252,34 260,20 Z"/>
          <path d="M 10,98 Q 25,108 34,92 Q 18,84 10,98 Z M 260,98 Q 245,108 236,92 Q 252,84 260,98 Z"/>
          <circle cx="22" cy="59" r="5"/><circle cx="248" cy="59" r="5"/>
        </g>
        <rect x="40" y="20" width="190" height="78" rx="3" fill="{PALETTE['cream']}" stroke="{PALETTE['gold']}" stroke-width="1.4"/>
        <text x="135" y="54" text-anchor="middle" font-family="Didot, Georgia, serif" font-size="13" letter-spacing="1.6" fill="{PALETTE['ink_dark']}">MERRY CHRISTMAS</text>
        <text x="135" y="75" text-anchor="middle" font-family="Optima, Helvetica, sans-serif" font-size="9.5" letter-spacing="1.3" fill="#7D5E38">WITH LOVE &amp; MITHAI</text>
      </g>

      <g transform="translate({bow_c[0]:.1f},{bow_c[1]:.1f}) rotate(-14)">
        <ellipse cx="4" cy="14" rx="58" ry="26" fill="#071B13" opacity="0.45"/>
        <path d="M -8,8 L -42,78 L -18,72 L 2,12 Z" fill="#9E212B" stroke="#75131B" stroke-width="1.2"/>
        <path d="M 10,8 L 48,74 L 22,82 L 0,14 Z" fill="#CD3D45" stroke="#8E1C24" stroke-width="1.2"/>
        <path d="M -6,-4 C -38,-48 -84,-34 -74,-2 C -66,22 -24,14 -6,4 Z" fill="#9E212B" stroke="#6E1118" stroke-width="1.2"/>
        <path d="M 6,-4 C 42,-46 86,-30 74,2 C 66,24 24,14 6,4 Z" fill="#B72D35" stroke="#78151D" stroke-width="1.2"/>
        <path d="M -4,-2 C -40,-34 -76,-12 -64,12 C -52,32 -16,16 -4,4 Z" fill="url(#grad-satin-wrap)" stroke="#881921" stroke-width="1.2"/>
        <path d="M 4,-2 C 44,-34 78,-8 64,16 C 50,34 16,16 4,4 Z" fill="url(#grad-satin-wrap)" stroke="#881921" stroke-width="1.2"/>
        <path d="M -52,0 C -40,-14 -20,-10 -12,-2" fill="none" stroke="#F49A92" stroke-width="3.2" stroke-linecap="round" opacity="0.65"/>
        <path d="M 52,2 C 40,-12 20,-8 12,-1" fill="none" stroke="#F49A92" stroke-width="3.2" stroke-linecap="round" opacity="0.65"/>
        <rect x="-14" y="-12" width="28" height="24" rx="7" fill="#B52731" stroke="#78131B" stroke-width="1.4"/>
      </g>
    </g>"""

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
     width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <sodipodi:namedview pagecolor="#F4ECE0" bordercolor="#666666" inkscape:document-units="px"/>
  {build_shared_defs()}
  {backdrop_layer}
  {rear_box_layer}
  {tray_layer}
  {fg_box_layer}
  {ribbon_layer}
</svg>"""
    path = OUT_DIR / "bombay-sweet-shop-christmas-hamper.svg"
    path.write_text(svg, encoding="utf-8")
    return path


def draw_dim_line(x1, y1, x2, y2, label, offset=0, label_offset=-7, vertical=False):
    """Draw clean CAD/packaging dimension line with extension ticks, arrowheads, and mm label."""
    c = PALETTE["dim_blue"]
    pill_w = max(54.0, len(label) * 7.4 + 12.0)
    if vertical:
        lx = x1 + offset
        ext = (
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{lx + (8 if offset >= 0 else -8):.1f}" y2="{y1:.1f}" stroke="{c}" stroke-width="0.9" opacity="0.65"/>'
            f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{lx + (8 if offset >= 0 else -8):.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="0.9" opacity="0.65"/>'
        )
        line = f'<line x1="{lx:.1f}" y1="{y1:.1f}" x2="{lx:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="1.3"/>'
        arr = (
            f'<polygon points="{lx},{y1} {lx-3.5},{y1+7} {lx+3.5},{y1+7}" fill="{c}"/>'
            f'<polygon points="{lx},{y2} {lx-3.5},{y2-7} {lx+3.5},{y2-7}" fill="{c}"/>'
        )
        tx, ty = lx + label_offset, (y1 + y2) / 2.0
        txt = (
            f'<g transform="translate({tx:.1f},{ty:.1f}) rotate(-90)">'
            f'<rect x="{-pill_w/2:.1f}" y="-9" width="{pill_w:.1f}" height="14" rx="2" fill="#FAF6EF" opacity="0.92"/>'
            f'<text x="0" y="2" text-anchor="middle" font-family="Menlo, Optima, sans-serif" font-weight="bold" font-size="11" fill="{c}">{label}</text>'
            f'</g>'
        )
        return f"<g>{ext}{line}{arr}{txt}</g>"

    ly = y1 + offset
    ext = (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x1:.1f}" y2="{ly + (8 if offset >= 0 else -8):.1f}" stroke="{c}" stroke-width="0.9" opacity="0.65"/>'
        f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{x2:.1f}" y2="{ly + (8 if offset >= 0 else -8):.1f}" stroke="{c}" stroke-width="0.9" opacity="0.65"/>'
    )
    line = f'<line x1="{x1:.1f}" y1="{ly:.1f}" x2="{x2:.1f}" y2="{ly:.1f}" stroke="{c}" stroke-width="1.3"/>'
    arr = (
        f'<polygon points="{x1},{ly} {x1+7},{ly-3.5} {x1+7},{ly+3.5}" fill="{c}"/>'
        f'<polygon points="{x2},{ly} {x2-7},{ly-3.5} {x2-7},{ly+3.5}" fill="{c}"/>'
    )
    tx, ty = (x1 + x2) / 2.0, ly + label_offset
    txt = (
        f'<rect x="{tx-pill_w/2:.1f}" y="{ty-11:.1f}" width="{pill_w:.1f}" height="14" rx="2" fill="#FAF6EF" opacity="0.92"/>'
        f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="Menlo, Optima, sans-serif" font-weight="bold" font-size="11" fill="{c}">{label}</text>'
    )
    return f"<g>{ext}{line}{arr}{txt}</g>"


def draw_angled_dim(p1, p2, label, nx=0, ny=-18):
    """Draw parallel dimension line along angled isometric vector p1->p2."""
    c = PALETTE["dim_blue"]
    pill_w = max(56.0, len(label) * 7.4 + 12.0)
    q1 = (p1[0] + nx, p1[1] + ny)
    q2 = (p2[0] + nx, p2[1] + ny)
    mx, my = (q1[0] + q2[0]) / 2.0, (q1[1] + q2[1]) / 2.0
    ang = math.degrees(math.atan2(q2[1] - q1[1], q2[0] - q1[0]))
    if ang > 90 or ang < -90:
        ang += 180
    return f"""
    <g>
      <line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="{c}" stroke-width="0.9" opacity="0.65"/>
      <line x1="{p2[0]:.1f}" y1="{p2[1]:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" stroke="{c}" stroke-width="0.9" opacity="0.65"/>
      <line x1="{q1[0]:.1f}" y1="{q1[1]:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" stroke="{c}" stroke-width="1.4"/>
      <circle cx="{q1[0]:.1f}" cy="{q1[1]:.1f}" r="2.8" fill="{c}"/>
      <circle cx="{q2[0]:.1f}" cy="{q2[1]:.1f}" r="2.8" fill="{c}"/>
      <g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})">
        <rect x="{-pill_w/2:.1f}" y="-15" width="{pill_w:.1f}" height="14" rx="2" fill="#FAF6EF" opacity="0.94"/>
        <text x="0" y="-4" text-anchor="middle" font-family="Menlo, Optima, sans-serif" font-weight="bold" font-size="11" fill="{c}">{label}</text>
      </g>
    </g>"""


def draw_crop_marks(x, y, w, h, bleed=12, arm=16):
    pts = [
        (x - bleed - arm, y, x - bleed, y), (x, y - bleed - arm, x, y - bleed),
        (x + w + bleed, y, x + w + bleed + arm, y), (x + w, y - bleed - arm, x + w, y - bleed),
        (x - bleed - arm, y + h, x - bleed, y + h), (x, y + h + bleed, x, y + h + bleed + arm),
        (x + w + bleed, y + h, x + w + bleed + arm, y + h), (x + w, y + h + bleed, x + w, y + h + bleed + arm),
    ]
    return "".join(
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#221D1A" stroke-width="1.1"/>'
        for x1, y1, x2, y2 in pts
    )


def draw_registration_mark(cx, cy, r=13):
    return (
        f'<g stroke="#221D1A" stroke-width="1.1" fill="none">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}"/><circle cx="{cx}" cy="{cy}" r="{r*0.45:.1f}"/>'
        f'<line x1="{cx-r-6}" y1="{cy}" x2="{cx+r+6}" y2="{cy}"/>'
        f'<line x1="{cx}" y1="{cy-r-6}" x2="{cx}" y2="{cy+r+6}"/></g>'
    )


def generate_complete_model_svg():
    """Generate comprehensive packaging model sheet with exact mm measurements,
    exploded 3D model, personal keepsake touches, and full structural dielines."""
    W, H = 2800, 2000
    bleed = 9  # 3mm bleed at 3px/mm for flat technical dielines (lid/base 2.0px/mm scale)
    s_mm = 2.0  # Exact 1 mm = 2.0 px orthographic scale for flat dielines!

    # --- SECTION 1 (Top-Left): 3D Exploded & Assembled Packaging Model (x=80..1240, y=135..1030) ---
    # Closed Hero Box at bottom-left of Section 1 (exact 249x179x62 mm ratio)
    f_tl, f_tr = (140, 620), (630, 505)
    f_bl, f_br = (290, 880), (780, 765)
    f_sk = (3, 34)
    f_bs = (4, 86)
    f_tl_sk, f_bl_sk, f_br_sk = (f_tl[0]+f_sk[0], f_tl[1]+f_sk[1]), (f_bl[0]+f_sk[0], f_bl[1]+f_sk[1]), (f_br[0]+f_sk[0], f_br[1]+f_sk[1])
    f_tl_bot, f_bl_bot, f_br_bot = (f_tl_sk[0]+f_bs[0], f_tl_sk[1]+f_bs[1]), (f_bl_sk[0]+f_bs[0], f_bl_sk[1]+f_bs[1]), (f_br_sk[0]+f_bs[0], f_br_sk[1]+f_bs[1])
    fg_mat = affine_matrix(f_tl, f_tr, f_bl, 900.0, 650.0)

    # Exploded Tray & Base at top-right of Section 1 (x=660..1210, y=185..540)
    et_tl, et_tr = (745, 225), (1145, 145)
    et_bl, et_br = (835, 455), (1235, 375)
    et_d = (3, 50)
    et_bl_b, et_br_b, et_tl_b = (et_bl[0]+et_d[0], et_bl[1]+et_d[1]), (et_br[0]+et_d[0], et_br[1]+et_d[1]), (et_tl[0]+et_d[0], et_tl[1]+et_d[1])
    etw_tl = map_uv(et_tl, et_tr, et_bl, 0.035, 0.05)
    etw_tr = map_uv(et_tl, et_tr, et_bl, 0.965, 0.05)
    etw_bl = map_uv(et_tl, et_tr, et_bl, 0.035, 0.95)
    etw_br = map_uv(et_tl, et_tr, et_bl, 0.965, 0.95)

    tray_mini_cells = [f'<polygon points="{poly_pts([etw_tl, etw_tr, etw_br, etw_bl])}" fill="#281D19"/>']
    for r in range(3):
        for c in range(4):
            if r == 2 and c in (2, 3):
                continue
            tray_mini_cells.append(draw_mithai_cell(etw_tl, etw_tr, etw_bl, c, r, 0.25, 1.0/3.0))
    for c in (1, 2, 3):
        pt = map_uv(etw_tl, etw_tr, etw_bl, c/4.0, 0.0)
        pb = map_uv(etw_tl, etw_tr, etw_bl, c/4.0, 0.667 if c == 3 else 1.0)
        tray_mini_cells.append(f'<line x1="{pt[0]:.1f}" y1="{pt[1]:.1f}" x2="{pb[0]:.1f}" y2="{pb[1]:.1f}" stroke="{PALETTE["gold"]}" stroke-width="3.2"/>')
    for r in (1, 2):
        pl = map_uv(etw_tl, etw_tr, etw_bl, 0.0, r/3.0)
        pr = map_uv(etw_tl, etw_tr, etw_bl, 1.0, r/3.0)
        tray_mini_cells.append(f'<line x1="{pl[0]:.1f}" y1="{pl[1]:.1f}" x2="{pr[0]:.1f}" y2="{pr[1]:.1f}" stroke="{PALETTE["gold_light"]}" stroke-width="3.4"/>')

    # Ribbon coordinates on closed hero model
    rb_lt = map_uv(f_tl, f_tr, f_bl, 0.0, 502, 900.0, 650.0)
    rb_lb = map_uv(f_tl, f_tr, f_bl, 0.0, 554, 900.0, 650.0)
    rb_rt = map_uv(f_tl, f_tr, f_bl, 900.0, 392, 900.0, 650.0)
    rb_rb = map_uv(f_tl, f_tr, f_bl, 900.0, 444, 900.0, 650.0)
    bow_c = map_uv(f_tl, f_tr, f_bl, 225, 498, 900.0, 650.0)
    mc_tl = map_uv(f_tl, f_tr, f_bl, 505, 434, 900.0, 650.0)
    mc_tr = map_uv(f_tl, f_tr, f_bl, 775, 401, 900.0, 650.0)
    mc_bl = map_uv(f_tl, f_tr, f_bl, 505, 548, 900.0, 650.0)
    mc_m = affine_matrix(mc_tl, mc_tr, mc_bl, 270.0, 118.0)

    sec1_model = f"""
      <rect x="75" y="160" width="1215" height="870" rx="8" fill="#F6F0E6" stroke="#D5C8B5" stroke-width="1.4"/>
      <!-- Exploded 3D Mithai Tray -->
      <polygon points="{poly_pts([et_tl, et_bl, et_bl_b, et_tl_b])}" fill="url(#grad-box-left)"/>
      <polygon points="{poly_pts([et_bl, et_br, et_br_b, et_bl_b])}" fill="url(#grad-box-right)"/>
      <polygon points="{poly_pts([et_tl, et_tr, et_br, et_bl])}" fill="{PALETTE['coral']}"/>
      {''.join(tray_mini_cells)}
      <!-- Tray mm dimensions -->
      {draw_angled_dim(et_tl, et_tr, "234 mm (TRAY W)", nx=-4, ny=-22)}
      {draw_angled_dim(et_tr, et_br, "164 mm (TRAY D)", nx=24, ny=-8)}
      {draw_dim_line(et_br[0]+8, et_br[1], et_br_b[0]+8, et_br_b[1], "36 mm", offset=22, label_offset=20, vertical=True)}

      <!-- Assembled Closed Hamper Box -->
      <polygon points="{poly_pts([f_tl_sk, f_bl_sk, f_bl_bot, f_tl_bot])}" fill="url(#grad-box-left)"/>
      <polygon points="{poly_pts([f_bl_sk, f_br_sk, f_br_bot, f_bl_bot])}" fill="url(#grad-box-right)"/>
      <polygon points="{poly_pts([f_tl, f_bl, f_bl_sk, f_tl_sk])}" fill="{PALETTE['emerald']}"/>
      <polygon points="{poly_pts([f_bl, f_br, f_br_sk, f_bl_sk])}" fill="#0E3325"/>
      <clipPath id="clip-m1-lid"><polygon points="{poly_pts([f_tl, f_tr, f_br, f_bl])}"/></clipPath>
      <g clip-path="url(#clip-m1-lid)"><g transform="{fg_mat}">{build_lid_artwork_layers(900, 650, include_plaque=True)}</g></g>
      <polygon points="{poly_pts([rb_lt, rb_rt, rb_rb, rb_lb])}" fill="url(#grad-satin-wrap)"/>
      <g transform="{mc_m}">
        <rect width="270" height="118" rx="4" fill="{PALETTE['coral']}" stroke="#9E222A" stroke-width="2"/>
        <rect x="40" y="20" width="190" height="78" rx="3" fill="{PALETTE['cream']}" stroke="{PALETTE['gold']}" stroke-width="1.4"/>
        <text x="135" y="54" text-anchor="middle" font-family="Didot, Georgia, serif" font-size="13" fill="{PALETTE['ink_dark']}">MERRY CHRISTMAS</text>
        <text x="135" y="75" text-anchor="middle" font-family="Optima, sans-serif" font-size="9.5" fill="#7D5E38">WITH LOVE &amp; MITHAI</text>
      </g>
      <g transform="translate({bow_c[0]:.1f},{bow_c[1]:.1f}) rotate(-14) scale(0.75)">
        <path d="M -8,8 L -42,78 L -18,72 L 2,12 Z" fill="#9E212B"/>
        <path d="M 10,8 L 48,74 L 22,82 L 0,14 Z" fill="#CD3D45"/>
        <path d="M -4,-2 C -40,-34 -76,-12 -64,12 C -52,32 -16,16 -4,4 Z" fill="url(#grad-satin-wrap)"/>
        <path d="M 4,-2 C 44,-34 78,-8 64,16 C 50,34 16,16 4,4 Z" fill="url(#grad-satin-wrap)"/>
        <rect x="-14" y="-12" width="28" height="24" rx="7" fill="#B52731"/>
      </g>

      <!-- Full Assembled Box mm Dimension Callouts -->
      {draw_angled_dim(f_tl, f_tr, "249 mm (OUTER W)", nx=-6, ny=-26)}
      {draw_angled_dim(f_tl, f_bl, "179 mm (OUTER D)", nx=-48, ny=22)}
      {draw_angled_dim(f_bl_bot, f_br_bot, "242 mm (BASE W)", nx=8, ny=28)}
      {draw_dim_line(f_tr[0]+14, f_tr[1], f_tr[0]+14, f_tr[1]+34, "24 mm LID", offset=24, label_offset=20, vertical=True)}
      {draw_dim_line(f_br[0]+12, f_br[1], f_br_bot[0]+12, f_br_bot[1], "62 mm TOTAL H", offset=30, label_offset=20, vertical=True)}

      <!-- Engineering Spec Callout Box inside Section 1 -->
      <rect x="850" y="545" width="415" height="445" rx="6" fill="#FAF6EF" stroke="#D5C8B5" stroke-width="1.3"/>
      <text x="872" y="576" font-family="Optima, sans-serif" font-weight="bold" font-size="13.5" letter-spacing="1.4" fill="#231B15">STRUCTURAL ASSEMBLY &amp; TOLERANCES</text>
      <line x1="872" y1="588" x2="1240" y2="588" stroke="#D5C8B5" stroke-width="1"/>
      <text x="872" y="614" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Lid Outer:    249 × 179 × 24 mm (2.0mm Kappa)</text>
      <text x="872" y="638" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Base Outer:   242 × 172 × 56 mm (1.5mm Fit Gap)</text>
      <text x="872" y="662" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Tray Outer:   234 × 164 × 36 mm (350gsm SBS)</text>
      <text x="872" y="686" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Mithai Cell:   56 ×  52 × 34 mm (10 Slots)</text>
      <text x="872" y="710" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Card Bay:     114 ×  52 × 34 mm (Double Cell)</text>
      <text x="872" y="734" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Satin Ribbon:  22 mm Width (2-Tone Woven)</text>
      <text x="872" y="758" font-family="Menlo, monospace" font-size="11.5" fill="#3A2F26">• Band / Tag:    96×44 mm  |  76×48 mm (Ø4mm)</text>
      <line x1="872" y1="776" x2="1240" y2="776" stroke="#D5C8B5" stroke-width="1"/>
      <text x="872" y="802" font-family="Optima, sans-serif" font-weight="bold" font-size="13" letter-spacing="1.2" fill="{PALETTE['crimson_dark']}">MEMORABLE PERSONAL TOUCHES ADDED</text>
      <text x="872" y="828" font-family="Optima, sans-serif" font-size="12" fill="#3A2F26">1. Inner-Lid Keepsake Dedication Seal ('Packed For /</text>
      <text x="872" y="848" font-family="Optima, sans-serif" font-size="12" fill="#3A2F26">   With Love' + BSS Embossed 2026 Wax Crest)</text>
      <text x="872" y="876" font-family="Optima, sans-serif" font-size="12" fill="#3A2F26">2. Secret Base-Floor '10-Sweet Tasting Map' &amp; Box</text>
      <text x="872" y="896" font-family="Optima, sans-serif" font-size="12" fill="#3A2F26">   Repurpose Keepsake Message beneath Lift Tray</text>
      <text x="872" y="924" font-family="Optima, sans-serif" font-size="12" fill="#3A2F26">3. Matching 'BSS' Foil Seal on Hang Tag &amp; Card</text>
      <text x="872" y="958" font-family="Menlo, monospace" font-size="10.5" fill="{PALETTE['dim_blue']}">SCALE 1:1 SPEC UNITS: MILLIMETERS (mm) ±0.5mm</text>
    """

    # --- SECTION 2 (Top-Right): Outer Lid Wrap 1:1 Dieline (249x179mm + 39mm flaps = 654x514px at 2px/mm) ---
    lw, lh = DIMS["lid_w"] * s_mm, DIMS["lid_d"] * s_mm  # 498 x 358
    lf = (DIMS["lid_h"] + DIMS["turn_in"]) * s_mm         # 78px (24mm skirt + 15mm wrap-in)
    lx, ly = 1490.0, 292.0
    l_bleed = DIMS["bleed_mm"] * s_mm  # 6px
    sec2_lid = f"""
      <rect x="{lx - l_bleed:.1f}" y="{ly - lf - l_bleed:.1f}" width="{lw + 2*l_bleed:.1f}" height="{lf + l_bleed:.1f}" fill="{PALETTE['emerald']}"/>
      <rect x="{lx - l_bleed:.1f}" y="{ly + lh:.1f}" width="{lw + 2*l_bleed:.1f}" height="{lf + l_bleed:.1f}" fill="{PALETTE['emerald']}"/>
      <rect x="{lx - lf - l_bleed:.1f}" y="{ly - l_bleed:.1f}" width="{lf + l_bleed:.1f}" height="{lh + 2*l_bleed:.1f}" fill="{PALETTE['emerald']}"/>
      <rect x="{lx + lw:.1f}" y="{ly - l_bleed:.1f}" width="{lf + l_bleed:.1f}" height="{lh + 2*l_bleed:.1f}" fill="{PALETTE['emerald']}"/>
      <g transform="translate({lx:.1f},{ly:.1f}) scale({lw/900.0:.4f},{lh/650.0:.4f})">
        {build_lid_artwork_layers(900, 650, include_plaque=True)}
      </g>
      <!-- Fold lines: outer skirt edge (24mm) + inner wrap lip (15mm) -->
      <rect x="{lx:.1f}" y="{ly:.1f}" width="{lw:.1f}" height="{lh:.1f}" fill="none" stroke="{PALETTE['fold_cyan']}" stroke-width="1.4" stroke-dasharray="7,4"/>
      <rect x="{lx-48:.1f}" y="{ly-48:.1f}" width="{lw+96:.1f}" height="{lh+96:.1f}" fill="none" stroke="#FFF2D6" stroke-width="1.0" stroke-dasharray="4,4" opacity="0.6"/>
      <!-- Die-cut perimeter -->
      <path d="M {lx},{ly-lf} H {lx+lw} V {ly} H {lx+lw+lf} V {ly+lh} H {lx+lw} V {ly+lh+lf} H {lx} V {ly+lh} H {lx-lf} V {ly} H {lx} Z"
            fill="none" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      {draw_crop_marks(lx-lf, ly-lf, lw+2*lf, lh+2*lf, bleed=l_bleed, arm=14)}
      <!-- Millimeter Dimension Callouts -->
      {draw_dim_line(lx, ly - lf, lx + lw, ly - lf, "249 mm (LID TOP W)", offset=-22, label_offset=-5)}
      {draw_dim_line(lx - lf, ly - lf, lx + lw + lf, ly - lf, "327 mm TOTAL FLAT SHEET", offset=-44, label_offset=-5)}
      {draw_dim_line(lx - lf, ly, lx - lf, ly + lh, "179 mm (LID D)", offset=-34, label_offset=-12, vertical=True)}
      {draw_dim_line(lx + lw, ly + lh, lx + lw, ly + lh + lf, "39 mm FLAP", offset=24, label_offset=18, vertical=True)}
    """

    # --- SECTION 3 (Middle-Right): Inner Lid Keepsake Liner & Base Story Liner ---
    il_w, il_h = 243 * 1.50, 173 * 1.50
    il_x, il_y = 1410.0, 845.0
    bl_w, bl_h = 236 * 1.62, 166 * 1.62
    bl_x, bl_y = 1885.0, 845.0

    sec3_liners = f"""
      <rect x="{il_x-6:.1f}" y="{il_y-6:.1f}" width="{il_w+12:.1f}" height="{il_h+12:.1f}" fill="{PALETTE['emerald']}"/>
      <g transform="translate({il_x:.1f},{il_y:.1f}) scale({il_w/900.0:.4f},{il_h/650.0:.4f})">
        {build_lid_artwork_layers(900, 650, include_plaque=False, include_keepsake=True)}
      </g>
      <rect x="{il_x:.1f}" y="{il_y:.1f}" width="{il_w:.1f}" height="{il_h:.1f}" fill="none" stroke="{PALETTE['cut_magenta']}" stroke-width="1.8"/>
      {draw_dim_line(il_x, il_y, il_x + il_w, il_y, "243 mm", offset=-20, label_offset=-6)}
      {draw_dim_line(il_x, il_y, il_x, il_y + il_h, "173 mm", offset=-24, label_offset=-12, vertical=True)}

      {draw_mithai_tasting_liner(bl_x, bl_y, bl_w, bl_h)}
      <rect x="{bl_x:.1f}" y="{bl_y:.1f}" width="{bl_w:.1f}" height="{bl_h:.1f}" fill="none" stroke="{PALETTE['cut_magenta']}" stroke-width="1.8"/>
      {draw_dim_line(bl_x, bl_y, bl_x + bl_w, bl_y, "236 mm", offset=-20, label_offset=-6)}
      {draw_dim_line(bl_x + bl_w, bl_y, bl_x + bl_w, bl_y + bl_h, "166 mm", offset=24, label_offset=20, vertical=True)}
    """

    # --- SECTION 4 (Bottom-Left): Rigid Box Base Wrap Dieline (242x172mm + 71mm flaps at 1.6px/mm) ---
    s_b = 1.6
    bw, bh = DIMS["base_w"] * s_b, DIMS["base_d"] * s_b            # 387.2 x 275.2
    bf = (DIMS["base_h"] + DIMS["turn_in"]) * s_b                    # 113.6 (56mm wall + 15mm lip)
    bx, by = 270.0, 1275.0
    sec4_base = f"""
      <rect x="{bx-6:.1f}" y="{by-bf-6:.1f}" width="{bw+12:.1f}" height="{bh+2*bf+12:.1f}" fill="{PALETTE['crimson']}"/>
      <rect x="{bx-bf-6:.1f}" y="{by-6:.1f}" width="{bw+2*bf+12:.1f}" height="{bh+12:.1f}" fill="{PALETTE['crimson']}"/>
      <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{PALETTE['emerald']}"/>
      <text x="{bx+bw/2:.1f}" y="{by+bh/2:.1f}" text-anchor="middle" font-family="Optima, sans-serif" font-size="13" letter-spacing="2.4" fill="{PALETTE['gold_light']}" opacity="0.75">BASE RIGID KAPPA BOARD (242 × 172 mm)</text>
      <g opacity="0.62">
        {draw_holly_cluster(bx+70, by-bf/2, 0.62, 12)} {draw_pomegranate(bx+bw/2, by-bf/2, 0.62, 0)} {draw_orange_slice(bx+bw-70, by-bf/2, 0.62, -15, half=True)}
        {draw_orange_slice(bx+70, by+bh+bf/2, 0.62, 15, half=True)} {draw_pomegranate(bx+bw/2, by+bh+bf/2, 0.62, 180)} {draw_holly_cluster(bx+bw-70, by+bh+bf/2, 0.62, 165)}
        {draw_holly_cluster(bx-bf/2, by+70, 0.62, -80)} {draw_pomegranate(bx-bf/2, by+bh/2, 0.62, -90)}
        {draw_pomegranate(bx+bw+bf/2, by+bh/2, 0.62, 90)} {draw_holly_cluster(bx+bw+bf/2, by+bh-70, 0.62, 95)}
      </g>
      <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="none" stroke="{PALETTE['fold_cyan']}" stroke-width="1.4" stroke-dasharray="7,4"/>
      <path d="M {bx},{by-bf} H {bx+bw} V {by} H {bx+bw+bf} V {by+bh} H {bx+bw} V {by+bh+bf} H {bx} V {by+bh} H {bx-bf} V {by} H {bx} Z"
            fill="none" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      {draw_crop_marks(bx-bf, by-bf, bw+2*bf, bh+2*bf, bleed=6, arm=12)}
      {draw_dim_line(bx, by - bf, bx + bw, by - bf, "242 mm (BASE W)", offset=-22, label_offset=-6)}
      {draw_dim_line(bx - bf, by - bf, bx + bw + bf, by - bf, "384 mm TOTAL WRAP", offset=-46, label_offset=-6)}
      {draw_dim_line(bx - bf, by, bx - bf, by + bh, "172 mm (BASE D)", offset=-30, label_offset=-12, vertical=True)}
      {draw_dim_line(bx + bw, by + bh, bx + bw, by + bh + bf, "71 mm (56+15)", offset=22, label_offset=20, vertical=True)}
    """

    # --- SECTION 5 (Bottom-Right): Tray (234x164mm), Slotted Dividers & Collateral ---
    tx, ty, tw, th = 1410.0, 1225.0, 234 * 1.85, 164 * 1.85  # 432.9 x 303.4
    grid = []
    for c in (1, 2, 3):
        gx = tx + c * (tw / 4.0)
        grid.append(f'<line x1="{gx:.1f}" y1="{ty:.1f}" x2="{gx:.1f}" y2="{ty + (2*th/3 if c==3 else th):.1f}" stroke="{PALETTE["gold"]}" stroke-width="3.2"/>')
    for r in (1, 2):
        gy = ty + r * (th / 3.0)
        grid.append(f'<line x1="{tx:.1f}" y1="{gy:.1f}" x2="{tx+tw:.1f}" y2="{gy:.1f}" stroke="{PALETTE["gold"]}" stroke-width="3.2"/>')
    labels = []
    for idx, (code, name) in enumerate(MITHAI_MENU):
        r, c = divmod(idx, 4)
        cx_c = tx + (c + 0.5) * (tw / 4.0)
        cy_c = ty + (r + 0.45) * (th / 3.0)
        labels.append(f'<text x="{cx_c:.1f}" y="{cy_c:.1f}" text-anchor="middle" font-family="Menlo, sans-serif" font-weight="bold" font-size="11" fill="{PALETTE["gold_light"]}">{code}</text>')
        labels.append(f'<text x="{cx_c:.1f}" y="{cy_c+16:.1f}" text-anchor="middle" font-family="Optima, sans-serif" font-size="9.5" fill="#D5C4AA">{name.split()[0]}</text>')
    labels.append(f'<text x="{tx+3*(tw/4.0):.1f}" y="{ty+2.45*(th/3.0):.1f}" text-anchor="middle" font-family="Optima, sans-serif" font-weight="bold" font-size="11" fill="{PALETTE["gold_light"]}">CARD BAY (114×52 mm)</text>')

    # Dividers + Collateral right of Tray
    dx, dy = 1910.0, 1225.0
    sec5_tray_coll = f"""
      <rect x="{tx-10:.1f}" y="{ty-10:.1f}" width="{tw+20:.1f}" height="{th+20:.1f}" fill="{PALETTE['crimson']}" stroke="{PALETTE['cut_magenta']}" stroke-width="1.8"/>
      <rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" fill="#261B17" stroke="{PALETTE['fold_cyan']}" stroke-width="1.3" stroke-dasharray="6,4"/>
      {''.join(grid)} {''.join(labels)}
      {draw_dim_line(tx, ty-10, tx + tw/4, ty-10, "56 mm", offset=-20, label_offset=-5)}
      {draw_dim_line(tx-10, ty-10, tx + tw + 10, ty-10, "234 mm (TRAY OUTER W)", offset=-46, label_offset=-5)}
      {draw_dim_line(tx-10, ty-10, tx-10, ty + th + 10, "164 mm (TRAY D)", offset=-28, label_offset=-12, vertical=True)}
      {draw_dim_line(tx + tw + 10, ty, tx + tw + 10, ty + th/3, "52 mm CELL", offset=24, label_offset=20, vertical=True)}

      <!-- Interlocking Gold Dividers (mm labeled) -->
      <rect x="{dx}" y="{dy}" width="420" height="44" fill="{PALETTE['gold']}" stroke="{PALETTE['cut_magenta']}" stroke-width="1.6"/>
      <line x1="{dx+105}" y1="{dy}" x2="{dx+105}" y2="{dy+22}" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      <line x1="{dx+210}" y1="{dy}" x2="{dx+210}" y2="{dy+22}" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      <line x1="{dx+315}" y1="{dy}" x2="{dx+315}" y2="{dy+22}" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      <text x="{dx+12}" y="{dy+31}" font-family="Menlo, sans-serif" font-size="11" fill="#3B290B">H-DIVIDER ×2  |  230 × 34 mm  (SLOTS @ 56, 114, 172 mm)</text>

      <rect x="{dx}" y="{dy+58}" width="295" height="44" fill="{PALETTE['gold']}" stroke="{PALETTE['cut_magenta']}" stroke-width="1.6"/>
      <line x1="{dx+98}" y1="{dy+80}" x2="{dx+98}" y2="{dy+102}" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      <line x1="{dx+197}" y1="{dy+80}" x2="{dx+197}" y2="{dy+102}" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      <text x="{dx+10}" y="{dy+78}" font-family="Menlo, sans-serif" font-size="9.5" fill="#3B290B">V-DIVIDER ×2 | 160×34 mm (@ 52, 106 mm)</text>

      <rect x="{dx}" y="{dy+116}" width="195" height="44" fill="{PALETTE['gold']}" stroke="{PALETTE['cut_magenta']}" stroke-width="1.6"/>
      <line x1="{dx+98}" y1="{dy+138}" x2="{dx+98}" y2="{dy+160}" stroke="{PALETTE['cut_magenta']}" stroke-width="2.0"/>
      <text x="{dx+10}" y="{dy+136}" font-family="Menlo, sans-serif" font-size="9.5" fill="#3B290B">V-SHORT ×1 | 106×34 mm</text>

      <!-- Collateral Cards with Exact mm Dimensions -->
      <!-- Belly-Band Card (96 x 44 mm -> 230 x 106 px) -->
      <rect x="{dx}" y="{dy+205}" width="230" height="106" fill="{PALETTE['coral']}" stroke="{PALETTE['cut_magenta']}" stroke-width="1.8"/>
      <rect x="{dx+30}" y="{dy+220}" width="170" height="76" rx="3" fill="{PALETTE['cream']}" stroke="{PALETTE['gold']}" stroke-width="1.3"/>
      <text x="{dx+115}" y="{dy+254}" text-anchor="middle" font-family="Didot, Georgia, serif" font-size="13" fill="{PALETTE['ink_dark']}">MERRY CHRISTMAS</text>
      <text x="{dx+115}" y="{dy+274}" text-anchor="middle" font-family="Optima, sans-serif" font-size="9.5" fill="#7D5E38">WITH LOVE &amp; MITHAI</text>
      {draw_dim_line(dx, dy+205, dx+230, dy+205, "96 × 44 mm BAND CARD", offset=-18, label_offset=-5)}

      <!-- Die-Cut Gift Hang Tag (76 x 48 mm -> 182 x 115 px) -->
      <polygon points="{dx+260},{dy+220} {dx+280},{dy+205} {dx+442},{dy+205} {dx+442},{dy+320} {dx+280},{dy+320} {dx+260},{dy+305}"
               fill="#EBDEC8" stroke="{PALETTE['cut_magenta']}" stroke-width="1.8"/>
      <rect x="{dx+292}" y="{dy+220}" width="136" height="84" rx="3" fill="#FAF5EB" stroke="#DFD0B4" stroke-width="1"/>
      <circle cx="{dx+276}" cy="{dy+262}" r="5" fill="#FFFFFF" stroke="{PALETTE['cut_magenta']}" stroke-width="1.3"/>
      <text x="{dx+360}" y="{dy+255}" text-anchor="middle" font-family="Optima, sans-serif" font-size="11" fill="#7D623C">TO / FROM</text>
      <text x="{dx+360}" y="{dy+280}" text-anchor="middle" font-family="Didot, serif" font-size="9.5" fill="{PALETTE['crimson_dark']}">BSS • 2026</text>
      {draw_dim_line(dx+260, dy+205, dx+442, dy+205, "76 × 48 mm (Ø4mm)", offset=-18, label_offset=-5)}

      <!-- Greeting Card (110 x 48 mm -> 264 x 115 px) -->
      <rect x="{dx+475}" y="{dy+205}" width="264" height="115" fill="{PALETTE['cream']}" stroke="{PALETTE['cut_magenta']}" stroke-width="1.8"/>
      <rect x="{dx+485}" y="{dy+215}" width="244" height="95" fill="none" stroke="{PALETTE['gold_dark']}" stroke-width="1.1" opacity="0.65"/>
      <text x="{dx+607}" y="{dy+256}" text-anchor="middle" font-family="Didot, Georgia, serif" font-size="13" letter-spacing="2" fill="#7D6238">SEASON'S SWEETINGS</text>
      <text x="{dx+607}" y="{dy+277}" text-anchor="middle" font-family="Optima, sans-serif" font-size="10" letter-spacing="1.4" fill="#9E8255">SHARE THE MITHAI MAGIC</text>
      {draw_dim_line(dx+475, dy+205, dx+739, dy+205, "110 × 48 mm CARD", offset=-18, label_offset=-5)}
    """

    swatches = [
        ("EMERALD BASE", PALETTE["emerald"], "C85 M35 Y75 K45"),
        ("CRIMSON WRAP", PALETTE["crimson"], "C15 M95 Y75 K10"),
        ("WARM CORAL", PALETTE["coral"], "C10 M82 Y68 K0"),
        ("ANTIQUE GOLD", PALETTE["gold"], "HOT FOIL PMS 871"),
        ("WARM CREAM", PALETTE["cream"], "150gsm UNCOATED"),
    ]
    sw_svg = "".join(
        f'<rect x="{1410 + i*260}" y="1760" width="44" height="44" rx="4" fill="{hx}" stroke="#221D1A" stroke-width="1"/>'
        f'<text x="{1465 + i*260}" y="1776" font-family="Optima, sans-serif" font-weight="bold" font-size="12" fill="#221D1A">{lbl}</text>'
        f'<text x="{1465 + i*260}" y="1792" font-family="Menlo, monospace" font-size="10.5" fill="#5A4C3E">{hx}</text>'
        f'<text x="{1465 + i*260}" y="1806" font-family="Optima, sans-serif" font-size="10" fill="#7A6856">{cm}</text>'
        for i, (lbl, hx, cm) in enumerate(swatches)
    )

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
     width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <sodipodi:namedview pagecolor="#FAF6EF" bordercolor="#666666" inkscape:document-units="px"/>
  {build_shared_defs()}

  <g inkscape:groupmode="layer" inkscape:label="00 Master Title Block &amp; Registration">
    <rect width="{W}" height="{H}" fill="#FAF6EF"/>
    <rect x="28" y="28" width="{W-56}" height="{H-56}" fill="none" stroke="#D5C8B5" stroke-width="1.3"/>
    {draw_registration_mark(56, 56)} {draw_registration_mark(W-56, 56)}
    {draw_registration_mark(56, H-56)} {draw_registration_mark(W-56, H-56)}
    <text x="112" y="72" font-family="Optima, Didot, Georgia, serif" font-weight="bold" font-size="26" letter-spacing="3.0" fill="#231B15">
      BOMBAY SWEET SHOP — CHRISTMAS LIMITED EDITION HAMPER (COMPLETE STRUCTURAL MODEL &amp; PRINT DIELINES)
    </text>
    <text x="112" y="100" font-family="Menlo, Optima, sans-serif" font-size="13" fill="#6A5A49">
      DIMENSIONS IN MILLIMETERS (mm)  |  BLEED: 3 mm  |  BLUE = DIMENSIONS  |  MAGENTA = DIE-CUT  |  CYAN DASH = FOLD / CREASE  |  GOLD = FOIL
    </text>
    <line x1="112" y1="116" x2="{W-112}" y2="116" stroke="#D5C8B5" stroke-width="1.4"/>
    <text x="75" y="148" font-family="Optima, sans-serif" font-weight="bold" font-size="14.5" letter-spacing="1.4" fill="#231B15">01 / ASSEMBLED &amp; EXPLODED 3D PACKAGING MODEL WITH MILLIMETER DIMENSIONS</text>
    <text x="1410" y="148" font-family="Optima, sans-serif" font-weight="bold" font-size="14.5" letter-spacing="1.4" fill="#231B15">02 / OUTER LID WRAP DIELINE (1:1 SCALE • 249 × 179 × 24 mm + 15 mm TURN-IN)</text>
    <text x="1410" y="796" font-family="Optima, sans-serif" font-weight="bold" font-size="14.5" letter-spacing="1.4" fill="#231B15">03 / PERSONAL TOUCHES: INNER LID KEEPSAKE SEAL (243×173 mm) &amp; SECRET MITHAI MAP LINER (236×166 mm)</text>
    <text x="140" y="1086" font-family="Optima, sans-serif" font-weight="bold" font-size="14.5" letter-spacing="1.4" fill="#231B15">04 / RIGID BOX BASE WRAP DIELINE (242 × 172 × 56 mm + 15 mm TURN-IN)</text>
    <text x="1410" y="1146" font-family="Optima, sans-serif" font-weight="bold" font-size="14.5" letter-spacing="1.4" fill="#231B15">05 / 12-COMPARTMENT MITHAI TRAY (234×164×36 mm), DIVIDERS &amp; COLLATERAL</text>
  </g>

  <g inkscape:groupmode="layer" inkscape:label="01 Assembled 3D Model &amp; Dimensions">{sec1_model}</g>
  <g inkscape:groupmode="layer" inkscape:label="02 Outer Lid Dieline &amp; Dimensions">{sec2_lid}</g>
  <g inkscape:groupmode="layer" inkscape:label="03 Personal Keepsake Liners">{sec3_liners}</g>
  <g inkscape:groupmode="layer" inkscape:label="04 Rigid Base Wrap Dieline">{sec4_base}</g>
  <g inkscape:groupmode="layer" inkscape:label="05 Mithai Tray, Dividers &amp; Collateral">{sec5_tray_coll}</g>
  <g inkscape:groupmode="layer" inkscape:label="06 Color Swatches &amp; Press Legend">
    {sw_svg}
    <text x="{W/2:.1f}" y="{H-46}" text-anchor="middle" font-family="Menlo, Optima, sans-serif" font-size="12" fill="#6A5A49">
      BOMBAY SWEET SHOP CHRISTMAS HAMPER  •  EDITABLE INKSCAPE (.SVG) + ILLUSTRATOR-COMPATIBLE (.AI) + PRINT PDF  •  2800 × 2000 px
    </text>
  </g>
</svg>"""
    path = OUT_DIR / "bombay-sweet-shop-complete-packaging-model.svg"
    path.write_text(svg, encoding="utf-8")
    return path


def generate_flat_lid_svg():
    """Flat standalone lid artwork + side flaps."""
    flap, pad, lid_w, lid_h = 82, 40, 900, 650
    canvas_w, canvas_h = lid_w + 2 * (flap + pad), lid_h + 2 * (flap + pad)
    ox, oy = flap + pad, flap + pad
    side_decor = f"""
      <g transform="translate({ox}, {oy - flap})">
        <rect width="{lid_w}" height="{flap}" fill="{PALETTE['emerald']}"/>
        {draw_pomegranate(130, 42, 0.72, -12)} {draw_holly_cluster(280, 42, 0.72, 10)}
        {draw_orange_slice(450, 42, 0.75, 0, half=True)} {draw_holly_cluster(620, 42, 0.72, -14)}
        {draw_pomegranate(770, 42, 0.72, 15)}
        {draw_star(205, 38, 9, 8)} {draw_star(365, 42, 8, 8)} {draw_star(535, 42, 8, 8)} {draw_star(695, 38, 9, 8)}
      </g>
      <g transform="translate({ox}, {oy + lid_h})">
        <rect width="{lid_w}" height="{flap}" fill="{PALETTE['emerald']}"/>
        {draw_holly_cluster(125, 42, 0.72, 18)} {draw_orange_slice(285, 42, 0.72, 22, half=False)}
        {draw_pomegranate(450, 42, 0.74, -8)} {draw_almond(560, 42, 0.78, 30)}
        {draw_holly_cluster(690, 42, 0.74, -18)} {draw_orange_slice(815, 44, 0.68, -20, half=True)}
        {draw_star(205, 40, 9, 8)} {draw_star(368, 38, 8, 8)} {draw_star(610, 40, 8, 8)}
      </g>
      <g transform="translate({ox - flap}, {oy})">
        <rect width="{flap}" height="{lid_h}" fill="{PALETTE['emerald']}"/>
        {draw_holly_cluster(41, 130, 0.72, 85)} {draw_pomegranate(41, 325, 0.72, -10)}
        {draw_orange_slice(41, 515, 0.70, 15, half=False)} {draw_star(41, 230, 8, 8)} {draw_star(41, 425, 8, 8)}
      </g>
      <g transform="translate({ox + lid_w}, {oy})">
        <rect width="{flap}" height="{lid_h}" fill="{PALETTE['emerald']}"/>
        {draw_orange_slice(41, 135, 0.70, -25, half=False)} {draw_pomegranate(41, 325, 0.72, 12)}
        {draw_holly_cluster(41, 520, 0.72, -80)} {draw_star(41, 230, 8, 8)} {draw_star(41, 425, 8, 8)}
      </g>"""
    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
     width="{canvas_w}" height="{canvas_h}" viewBox="0 0 {canvas_w} {canvas_h}">
  <sodipodi:namedview pagecolor="#F4ECE0" bordercolor="#666666" inkscape:document-units="px"/>
  {build_shared_defs()}
  <g inkscape:groupmode="layer" inkscape:label="Sheet Background"><rect width="{canvas_w}" height="{canvas_h}" fill="#F4ECE0"/></g>
  <g inkscape:groupmode="layer" inkscape:label="Side Wrap Flaps">{side_decor}</g>
  <g transform="translate({ox},{oy})">{build_lid_artwork_layers(lid_w, lid_h, include_plaque=True)}</g>
  <g inkscape:groupmode="layer" inkscape:label="Dieline Fold &amp; Cut Guides">
    <rect x="{ox}" y="{oy}" width="{lid_w}" height="{lid_h}" fill="none" stroke="#FFF2D6" stroke-width="1.4" stroke-dasharray="8,6" opacity="0.75"/>
    <path d="M {ox},{oy-flap} H {ox+lid_w} V {oy} H {ox+lid_w+flap} V {oy+lid_h} H {ox+lid_w} V {oy+lid_h+flap} H {ox} V {oy+lid_h} H {ox-flap} V {oy} H {ox} Z"
          fill="none" stroke="#E04F54" stroke-width="1.8"/>
    <text x="{ox+lid_w/2:.1f}" y="{canvas_h - 14}" text-anchor="middle" font-family="Optima, sans-serif" font-size="13" fill="#5A4A3C">
      BOMBAY SWEET SHOP • CHRISTMAS HAMPER LID DIELINE (249 × 179 mm TOP + 24 mm SKIRT + 15 mm TURN-IN)
    </text>
  </g>
</svg>"""
    path = OUT_DIR / "bombay-sweet-shop-lid-artwork.svg"
    path.write_text(svg, encoding="utf-8")
    return path


def main():
    lid_svg = generate_flat_lid_svg()
    hero_svg = generate_hero_mockup_svg()
    model_svg = generate_complete_model_svg()
    for p, min_sz in ((lid_svg, 5000), (hero_svg, 10000), (model_svg, 15000)):
        assert p.exists() and p.stat().st_size > min_sz
        ET.parse(p)
        print(f"Generated {p}")


if __name__ == "__main__":
    main()
