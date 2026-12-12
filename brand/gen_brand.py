"""Génère l'identité Node4u : nœud de Salomon tourné à 45°, gaps transparents (masques).

Usage (depuis brand/) :
  python gen_brand.py .                                         -> les SVG
  ./render.sh node4u-avatar.svg node4u-avatar.png 1024 1024     -> PNG via Edge headless
  ./render.sh node4u-social.svg node4u-social.png 1280 640
  ./render.sh node4u-logo.svg node4u-logo.png <largeur viewBox> 400
  apple-touch-icon.png : node4u-avatar.png réduit à 180 px avec Pillow (Edge refuse une fenêtre si petite).
"""
import math, os, sys

OUT = sys.argv[1]
GOLD, BG, INK2 = "#F2C94C", "#0B0D12", "#A9B2C3"

# Géométrie locale (avant rotation), centre (0,0)
L, R = 200.0, 108.0   # centre des lobes, rayon (ligne médiane)
W = 50.0              # demi-écart des jambes au centre
BAND, GAP = 58.0, 12.0
S, K = 56.0, 32.0     # zone de lissage de la taille

def f(v): return f"{v:.2f}".rstrip("0").rstrip(".")

# Tangente depuis (0,-W) au cercle (L,0,R), point haut
dx, dy = L, W
d = math.hypot(dx, dy)
ang_c = math.atan2(dy, dx)            # direction W->C (y vers le bas)
ang_t = math.asin(R / d)
a = ang_c - ang_t                     # direction de la tangente (côté haut)
t = math.sqrt(d * d - R * R)
Tx, Ty = t * math.cos(a), -W + t * math.sin(a)
m = math.tan(a)                       # pente de la jambe haute droite (dy/dx, y<0 → |y| croît)
ys = -W + m * S                       # y de la jambe haute à x=S

def loop_path():
    # jambe haute droite (S,ys) -> tangente, arc autour du lobe droit, jambe basse, etc.
    p = [f"M{f(S)} {f(ys)}", f"L{f(Tx)} {f(Ty)}",
         f"A{f(R)} {f(R)} 0 1 1 {f(Tx)} {f(-Ty)}",
         f"L{f(S)} {f(-ys)}",
         f"C{f(S-K)} {f(-ys + K*m)} {f(-S+K)} {f(-ys + K*m)} {f(-S)} {f(-ys)}",
         f"L{f(-Tx)} {f(-Ty)}",
         f"A{f(R)} {f(R)} 0 1 1 {f(-Tx)} {f(Ty)}",
         f"L{f(-S)} {f(ys)}",
         f"C{f(-S+K)} {f(ys - K*m)} {f(S-K)} {f(ys - K*m)} {f(S)} {f(ys)}Z"]
    return " ".join(p)

P = loop_path()
EXT = L + R + BAND / 2                # demi-étendue le long d'un axe local

def mark_defs(uid):
    """defs : boucles A (horizontale) et B (verticale), masques de croisement."""
    big = 600
    return f"""<defs>
    <path id="{uid}A" d="{P}"/>
    <use id="{uid}B" href="#{uid}A" transform="rotate(90)"/>
    <clipPath id="{uid}qA"><rect x="-{big}" y="-{big}" width="{big}" height="{big}"/><rect x="0" y="0" width="{big}" height="{big}"/></clipPath>
    <clipPath id="{uid}qB"><rect x="0" y="-{big}" width="{big}" height="{big}"/><rect x="-{big}" y="0" width="{big}" height="{big}"/></clipPath>
    <mask id="{uid}mB" maskUnits="userSpaceOnUse" x="-{big}" y="-{big}" width="{2*big}" height="{2*big}">
      <rect x="-{big}" y="-{big}" width="{2*big}" height="{2*big}" fill="#fff"/>
      <use href="#{uid}A" fill="none" stroke="#000" stroke-width="{f(BAND+2*GAP)}" clip-path="url(#{uid}qA)"/>
    </mask>
    <mask id="{uid}mA" maskUnits="userSpaceOnUse" x="-{big}" y="-{big}" width="{2*big}" height="{2*big}">
      <rect x="-{big}" y="-{big}" width="{2*big}" height="{2*big}" fill="#fff"/>
      <use href="#{uid}B" fill="none" stroke="#000" stroke-width="{f(BAND+2*GAP)}" clip-path="url(#{uid}qB)"/>
    </mask>
  </defs>"""

def mark_group(uid, cx, cy, scale, color=GOLD):
    return f"""<g transform="translate({f(cx)} {f(cy)}) scale({f(scale)}) rotate(45)" fill="none" stroke="{color}" stroke-width="{f(BAND)}">
    <use href="#{uid}B" mask="url(#{uid}mB)"/>
    <use href="#{uid}A" mask="url(#{uid}mA)"/>
  </g>"""

# Étendue écran après rotation 45° : lobe centré à L/√2 sur chaque axe
HALF = L / math.sqrt(2) + R + BAND / 2   # demi-largeur de la boîte englobante

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
            f"\n  <title>{title}</title>\n{body}\n</svg>\n")

def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)

FONT = "'Segoe UI', system-ui, -apple-system, Roboto, sans-serif"
GRAIN = """<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .05 0"/></filter>"""

# 1. Symbole seul, fond transparent
pad = 8
side = 2 * (HALF + pad)
write("node4u-mark.svg", svg(int(side), int(side), mark_defs("m") + "\n  " + mark_group("m", side/2, side/2, 1), "Node4u"))

# 2. Avatar 1024 : fond plein, symbole ~58 % (survit au recadrage rond)
sc = 0.58 * 1024 / (2 * HALF)
write("node4u-avatar.svg", svg(1024, 1024,
      f'  <rect width="1024" height="1024" fill="{BG}"/>\n  ' + mark_defs("a") + "\n  " + mark_group("a", 512, 512, sc), "Node4u"))

# 3. Favicon : carré arrondi sombre, symbole serré
sc = 0.80 * 64 / (2 * HALF)
write("favicon.svg", svg(64, 64,
      f'  <rect width="64" height="64" rx="14" fill="{BG}"/>\n  ' + mark_defs("f") + "\n  " + mark_group("f", 32, 32, sc), "Node4u"))

# 4. Logo horizontal, fond transparent (pour fonds sombres)
H = 400
sc = H * 0.86 / (2 * HALF)
mark_w = 2 * HALF * sc
cap = H * 0.30
tx = H * 0.07 + mark_w + H * 0.16
text_w = cap * 5.0                        # largeur mesurée de « NODE4U » (Segoe UI Bold, espacement .18em)
Wl = int(tx + text_w + H * 0.07)
logo_body = (mark_defs("l") + "\n  " + mark_group("l", H*0.07 + mark_w/2, H/2, sc) +
             f'\n  <text x="{f(tx)}" y="{f(H/2 + cap*0.36)}" fill="{GOLD}" font-family="{FONT}" font-weight="700" '
             f'font-size="{f(cap)}" letter-spacing="{f(cap*0.18)}">NODE4U</text>')
write("node4u-logo.svg", svg(Wl, H, "  " + logo_body, "Node4u"))

# 5. Aperçu social GitHub / Open Graph 1280x640
sc = 300 / (2 * HALF)
social = f"""  <defs>{GRAIN}</defs>
  <rect width="1280" height="640" fill="{BG}"/>
  <rect width="1280" height="640" filter="url(#grain)"/>
  {mark_defs("s")}
  {mark_group("s", 640, 250, sc)}
  <text x="640" y="490" text-anchor="middle" fill="{GOLD}" font-family="{FONT}" font-weight="700" font-size="64" letter-spacing="12">NODE4U</text>
  <text x="640" y="550" text-anchor="middle" fill="{INK2}" font-family="{FONT}" font-size="28">Four Nym mixnodes · Privacy is a right, not a feature.</text>"""
write("node4u-social.svg", svg(1280, 640, social, "Node4u"))

# 6. Avatar avec le nom (profil Telegram dédié) : tout tient dans le cercle de recadrage
sc = 0.40 * 1024 / (2 * HALF)
write("node4u-avatar-text.svg", svg(1024, 1024,
      f'  <rect width="1024" height="1024" fill="{BG}"/>\n  ' + mark_defs("t") + "\n  " + mark_group("t", 512, 430, sc) +
      f'\n  <text x="{512 + 9}" y="790" text-anchor="middle" fill="{GOLD}" font-family="{FONT}" font-weight="700" '
      f'font-size="104" letter-spacing="18">NODE4U</text>', "Node4u"))

# 7. Avatar gravé : texte sombre dans la bande dorée des lobes (haut-gauche « NODE4U », bas-droite « NYM »)
sc = 0.70 * 1024 / (2 * HALF)               # plus grand : le texte grossit avec, pointes des lobes à ~430 px du centre
off = L * sc / math.sqrt(2)                 # décalage du centre des lobes sur chaque axe
rl, fs = R * sc, BAND * sc * 0.64           # rayon médian du lobe, taille du texte
ch = fs * 0.70
def arc(cx, cy, r, mid, span, sweep):
    a1, a2 = math.radians(mid - span), math.radians(mid + span)
    if not sweep: a1, a2 = a2, a1
    return (f"M{cx + r*math.cos(a1):.2f} {cy + r*math.sin(a1):.2f} "
            f"A{r:.2f} {r:.2f} 0 0 {sweep} {cx + r*math.cos(a2):.2f} {cy + r*math.sin(a2):.2f}")
tl = arc(512 - off, 512 - off, rl - ch/2, 225, 85, 1)   # sens horaire : lettres vers l'extérieur
br = arc(512 + off, 512 + off, rl + ch/2, 45, 85, 0)    # sens anti-horaire : lettres vers le centre du lobe
eng = f"""  <rect width="1024" height="1024" fill="{BG}"/>
  {mark_defs("e")}
  {mark_group("e", 512, 512, sc)}
  <defs><path id="lobeTL" d="{tl}"/><path id="lobeBR" d="{br}"/></defs>
  <g fill="{BG}" font-family="{FONT}" font-weight="700" font-size="{fs:.1f}" letter-spacing="{fs*0.16:.1f}" text-anchor="middle">
    <text><textPath href="#lobeTL" startOffset="50%">NODE4U</textPath></text>
    <text><textPath href="#lobeBR" startOffset="50%">NYM</textPath></text>
  </g>"""
write("node4u-avatar-engraved.svg", svg(1024, 1024, eng, "Node4u"))

print("ok", int(side), Wl)
