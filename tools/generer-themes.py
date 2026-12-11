#!/usr/bin/env python3
"""Génère les 10 thèmes : jeux de couleurs KDE + fonds d'écran + aperçus (nom lu dans le fichier NOM).
Usage : python3 tools/generer-themes.py   (nécessite : pip install cairocffi pillow)
"""
import math, random, os, io
import cairocffi as cairo
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RF = os.path.join(ROOT, "payload", "rootfs", "usr", "share")
NOM = open(os.path.join(ROOT, "NOM")).read().strip()          # ex: MonOS
SLUG = NOM.lower()                                              # ex: monos
COURT = NOM[:-2] if NOM.upper().endswith("OS") and len(NOM) > 3 else NOM   # ex: Mon
PREFIX = COURT[:1].upper() + COURT[1:].lower()
W, H = 2560, 1440

def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))

# id, nom affiché, clair?, fond, surface, texte, texte atténué, accent, accent 2
THEMES = [
    ("neon",     "Néon",         False, "#0b0716", "#160f2b", "#ece6ff", "#8f84b8", "#00e5ff", "#ff2bd6"),
    ("patrouille","Patrouille",       False, "#070d1a", "#0f1a30", "#e6edf7", "#7f8ea8", "#2f7bff", "#ff2e3d"),
    ("biolum",   "Bioluminescence",   False, "#03121a", "#08222d", "#dcfbf6", "#6fa8a3", "#2ef2c4", "#9a5cff"),
    ("carbone",  "Rouge Carbone",     False, "#0a0a0b", "#17171a", "#f1f1f1", "#8a8a90", "#ff1e2d", "#ff6a3d"),
    ("arctique", "Arctique",          False, "#0f1724", "#1a2537", "#e8f1fb", "#8796ad", "#88c0d0", "#b48ead"),
    ("synthwave","Synthwave",         False, "#140a26", "#221338", "#ffe9f6", "#a98bc2", "#ff4fa3", "#ffb347"),
    ("matrice",  "Matrice",           False, "#020803", "#081a0b", "#c9ffd2", "#4f8f5a", "#22ff55", "#a8ff3e"),
    ("imperial", "Or Impérial",       False, "#0b0a08", "#18160f", "#f5ecd7", "#9a8f74", "#d4af37", "#f3d27a"),
    ("sakura",   "Sakura",            True,  "#fff5f7", "#ffe4ea", "#3b2730", "#8c6b76", "#e8508a", "#9b6bd8"),
    ("papier",   "Papier",            True,  "#f6f4ef", "#ebe8e1", "#26251f", "#77746b", "#2d6cdf", "#e0723a"),
]

# ---------------------------------------------------------------- outils dessin
def lin(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c, a in stops: g.add_color_stop_rgba(o, *hx(c), a)
    return g

def glow(ctx, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *hx(col), a); g.add_color_stop_rgba(1, *hx(col), 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def fill_bg(ctx, top, bottom):
    ctx.set_source(lin(ctx, 0, 0, 0, H, [(0, top, 1), (1, bottom, 1)])); ctx.paint()

def mix(a, b, t):
    A, B = hx(a), hx(b)
    return "#" + "".join(f"{int((A[i]*(1-t)+B[i]*t)*255):02x}" for i in range(3))

def persp_grid(ctx, horizon, col, a=0.5, n=24):
    ctx.set_line_width(2)
    for i in range(-n, n + 1):
        ctx.move_to(W / 2 + i * 40, horizon); ctx.line_to(W / 2 + i * 420, H)
    for k in range(1, 18):
        y = horizon + (H - horizon) * (k / 18) ** 2.2
        ctx.move_to(0, y); ctx.line_to(W, y)
    ctx.set_source(lin(ctx, 0, horizon, 0, H, [(0, col, 0), (1, col, a)])); ctx.stroke()

def brand(ctx, col, a=0.5, light=False):
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(30); ctx.set_source_rgba(*hx(col), a)
    ctx.move_to(W - 230, H - 70); ctx.show_text(" ".join(COURT.upper()))

# ---------------------------------------------------------------- 10 fonds
def wp_neon(ctx, t):
    fill_bg(ctx, "#05030c", t[3])
    glow(ctx, W*.5, H*.42, 900, t[8], .35); glow(ctx, W*.5, H*.42, 500, t[7], .25)
    ctx.set_line_width(6); ctx.set_source_rgba(*hx(t[7]), .9)
    ctx.arc(W*.5, H*.42, 260, math.pi, 2*math.pi); ctx.stroke()
    persp_grid(ctx, H*.42, t[8], .7)
    ctx.set_source(lin(ctx, 0, H*.42-2, 0, H*.42+2, [(0, t[7], 1), (1, t[7], 1)]))
    ctx.rectangle(0, H*.42-1, W, 3); ctx.fill()
    brand(ctx, t[7], .6)

def wp_patrouille(ctx, t):
    fill_bg(ctx, "#03060d", t[3])
    for i in range(14):
        ctx.set_source_rgba(1, 1, 1, .025); x = -400 + i * 230
        ctx.move_to(x, H); ctx.line_to(x + 600, 0); ctx.line_to(x + 690, 0); ctx.line_to(x + 90, H); ctx.fill()
    glow(ctx, W*.30, -80, 1000, t[7], .55); glow(ctx, W*.70, -80, 1000, t[8], .5)
    for side, col in ((0, t[7]), (1, t[8])):
        x0 = W*.5 - 520 if side == 0 else W*.5 + 20
        for k in range(5):
            ctx.set_source_rgba(*hx(col), .95 - k*.12)
            ctx.rectangle(x0 + k*102, 70, 90, 26); ctx.fill()
    city = random.Random(7)
    x = 0
    while x < W:
        w = city.randint(60, 180); h = city.randint(120, 460)
        ctx.set_source_rgba(0, 0, 0, .55); ctx.rectangle(x, H-h, w, h); ctx.fill()
        for wy in range(int(H-h+20), H-20, 38):
            for wx in range(x+12, x+w-12, 28):
                if city.random() < .3:
                    ctx.set_source_rgba(1, .85, .55, .35); ctx.rectangle(wx, wy, 10, 14); ctx.fill()
        x += w + 6
    brand(ctx, "#ffffff", .5)

def wp_biolum(ctx, t):
    fill_bg(ctx, "#010a0f", t[3])
    r = random.Random(3)
    glow(ctx, W*.2, H*.9, 900, t[8], .25); glow(ctx, W*.8, H*.8, 900, t[7], .22)
    for s in range(9):
        ctx.set_line_width(r.uniform(2, 5)); col = t[7] if s % 2 else t[8]
        x = r.uniform(0, W); ctx.move_to(x, H)
        for k in range(6):
            ctx.rel_curve_to(r.uniform(-160, 160), -120, r.uniform(-160, 160), -200, r.uniform(-120, 120), -260)
        ctx.set_source_rgba(*hx(col), .55); ctx.stroke()
    for _ in range(420):
        x, y, s = r.uniform(0, W), r.uniform(0, H), r.uniform(2, 10)
        col = t[7] if r.random() < .7 else t[8]
        glow(ctx, x, y, s*4, col, .35); ctx.set_source_rgba(*hx(col), .9); ctx.arc(x, y, s*.35, 0, 7); ctx.fill()
    brand(ctx, t[7], .6)

def wp_carbone(ctx, t):
    fill_bg(ctx, "#050505", "#121214")
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            if (x // 8 + y // 8) % 2 == 0:
                ctx.set_source_rgba(1, 1, 1, .018); ctx.rectangle(x, y, 8, 8)
    ctx.fill()
    r = random.Random(11)
    glow(ctx, W*.72, H*.5, 1100, t[7], .3)
    for _ in range(16):
        cx, cy = r.uniform(W*.45, W), r.uniform(0, H); s = r.uniform(80, 420)
        ctx.move_to(cx, cy); ctx.line_to(cx + s, cy + s*.3); ctx.line_to(cx + s*.2, cy + s); ctx.close_path()
        ctx.set_source_rgba(*hx(t[7] if r.random() < .7 else t[8]), r.uniform(.15, .7)); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*hx(t[7]), .9)
    ctx.move_to(W*.42, H); ctx.line_to(W*.62, 0); ctx.stroke()
    brand(ctx, t[7], .7)

def wp_arctique(ctx, t):
    fill_bg(ctx, "#0b1220", "#3b4b66")
    glow(ctx, W*.68, H*.28, 420, "#e8f1fb", .25)
    ctx.set_source_rgba(.95, .97, 1, .9); ctx.arc(W*.68, H*.28, 70, 0, 7); ctx.fill()
    r = random.Random(5)
    layers = ["#4c5f7e", "#3a4a66", "#2b3850", "#1d273a", "#121a28"]
    for i, col in enumerate(layers):
        base = H*.5 + i*150; ctx.move_to(0, H); x = 0; ctx.line_to(0, base)
        while x < W:
            x += r.uniform(120, 320); ctx.line_to(x, base - r.uniform(40, 260 - i*30))
        ctx.line_to(W, H); ctx.close_path(); ctx.set_source_rgb(*hx(col)); ctx.fill()
    for _ in range(250):
        ctx.set_source_rgba(1, 1, 1, r.uniform(.2, .8)); ctx.arc(r.uniform(0, W), r.uniform(0, H*.5), r.uniform(.8, 2), 0, 7); ctx.fill()
    brand(ctx, t[7], .7)

def wp_synthwave(ctx, t):
    fill_bg(ctx, "#0d0620", "#3d1452")
    cx, cy, R = W*.5, H*.5, 330
    glow(ctx, cx, cy, 900, t[7], .35)
    ctx.save(); ctx.arc(cx, cy, R, 0, 7); ctx.clip()
    ctx.set_source(lin(ctx, 0, cy-R, 0, cy+R, [(0, "#ffe45c", 1), (.55, t[8], 1), (1, t[7], 1)])); ctx.paint()
    for k in range(7):
        y = cy + 20 + k*(k+6)*4.2; ctx.set_source_rgb(*hx("#24103c")); ctx.rectangle(cx-R, y, 2*R, 4 + k*2.5); ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(*hx("#12081f")); ctx.rectangle(0, H*.5+150, W, H); ctx.fill()
    r = random.Random(2); ctx.move_to(0, H*.5+150); x = 0
    while x < W:
        x += r.uniform(90, 220); ctx.line_to(x, H*.5+150 - r.uniform(20, 140))
    ctx.line_to(W, H*.5+150); ctx.close_path(); ctx.set_source_rgb(*hx("#1c0d33")); ctx.fill()
    ctx.save(); ctx.translate(0, 150); persp_grid(ctx, H*.5, t[7], .9); ctx.restore()
    brand(ctx, t[8], .7)

def wp_matrice(ctx, t):
    fill_bg(ctx, "#000000", "#010a03")
    r = random.Random(9)
    kana = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789Z:.=*+-<>"
    for layer, (size, alpha) in enumerate(((18, .35), (26, .7), (34, 1.0))):
        ctx.select_font_face("Noto Sans Mono CJK JP", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(size)
        step = size + 6
        for col in range(r.randint(0, step), W, step * (3 - layer)):
            if r.random() < .3: continue
            length = r.randint(10, 45); start = r.randint(-25, 50)
            for k in range(length):
                y = (start + k) * step
                if y < 0 or y > H + step: continue
                a = (k / length) ** 1.8 * alpha
                head = k == length - 1
                ctx.set_source_rgba(*(hx("#eaffea") if head else hx(t[7])), (.95 if head else .08 + .85*a))
                ctx.move_to(col, y); ctx.show_text(r.choice(kana))
                if head: glow(ctx, col + size/2, y - size/3, size*1.6, t[7], .35*alpha)
    glow(ctx, W*.5, H*.46, 700, "#000000", .85)
    glow(ctx, W*.5, H*.46, 520, t[7], .10)
    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(190); word = COURT.upper()
    xb, _, tw_, _, _, _ = ctx.text_extents(word); x0 = W*.5 - tw_/2 - xb; y0 = H*.47
    for rad, a in ((14, .10), (8, .18), (4, .35)):
        ctx.set_source_rgba(*hx(t[7]), a)
        for dx in (-rad, rad):
            for dy in (-rad, rad):
                ctx.move_to(x0 + dx, y0 + dy); ctx.show_text(word)
    ctx.set_source_rgb(*hx("#d9ffe0")); ctx.move_to(x0, y0); ctx.show_text(word)
    ctx.set_font_size(30); sub = "wake up, joueur..."
    xb2, _, tw2, _, _, _ = ctx.text_extents(sub); ctx.set_source_rgba(*hx(t[7]), .9)
    ctx.move_to(W*.5 - tw2/2 - xb2, y0 + 90); ctx.show_text(sub)

def wp_imperial(ctx, t):
    fill_bg(ctx, "#070605", "#14110b")
    glow(ctx, W*.5, H*.5, 1000, t[7], .12)
    ctx.set_source(lin(ctx, 0, 0, W, H, [(0, "#8a6d1f", 1), (.5, t[8], 1), (1, "#8a6d1f", 1)]))
    cx, cy = W*.5, H*.5; ctx.set_line_width(2.2)
    for i in range(1, 15):
        ctx.arc(cx, cy, i*64, math.pi*1.0, math.pi*2.0); ctx.new_sub_path()
    for a in range(0, 181, 9):
        ang = math.radians(180 + a); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ang)*1000, cy + math.sin(ang)*1000)
    ctx.stroke()
    ctx.set_line_width(3)
    for k in (40, 56):
        ctx.rectangle(k, k, W - 2*k, H - 2*k)
    ctx.stroke()
    ctx.set_source_rgba(*hx("#0b0a08"), 1); ctx.rectangle(0, cy + 2, W, H); ctx.fill()
    ctx.set_source(lin(ctx, 0, 0, W, 0, [(0, t[7], 0), (.5, t[8], 1), (1, t[7], 0)]))
    ctx.rectangle(W*.15, cy, W*.7, 3); ctx.fill()
    brand(ctx, t[7], .8)

def wp_sakura(ctx, t):
    fill_bg(ctx, "#fff7f9", "#ffd9e4")
    glow(ctx, W*.2, H*.2, 900, "#ffffff", .8); glow(ctx, W*.85, H*.85, 800, t[8], .12)
    r = random.Random(4)
    ctx.set_line_width(26); ctx.set_source_rgba(*hx("#5a3b45"), .85); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(W, H*.2); ctx.curve_to(W*.8, H*.25, W*.7, H*.1, W*.5, H*.18); ctx.stroke()
    ctx.set_line_width(12); ctx.move_to(W*.78, H*.22); ctx.curve_to(W*.72, H*.35, W*.66, H*.32, W*.6, H*.4); ctx.stroke()
    for _ in range(260):
        x = r.uniform(W*.35, W) if r.random() < .6 else r.uniform(0, W); y = r.uniform(0, H)
        ctx.save(); ctx.translate(x, y); ctx.rotate(r.uniform(0, 6.3)); ctx.scale(1, .6)
        s = r.uniform(8, 22); ctx.arc(0, 0, s, 0, 7); ctx.restore()
        ctx.set_source_rgba(*hx(r.choice([t[7], "#ff9ec0", "#ffc4d6"])), r.uniform(.35, .9)); ctx.fill()
    brand(ctx, t[7], .6)

def wp_papier(ctx, t):
    fill_bg(ctx, "#f8f6f1", "#ece8df")
    cx, cy = W*.62, H*.55; ctx.set_line_width(1.6)
    r = random.Random(8)
    for i in range(1, 34):
        ctx.new_path(); R = i * 34
        for k in range(0, 361, 4):
            a = math.radians(k); d = R * (1 + .08*math.sin(a*3 + i*.3) + .04*math.sin(a*5))
            (ctx.move_to if k == 0 else ctx.line_to)(cx + math.cos(a)*d*1.3, cy + math.sin(a)*d)
        ctx.close_path(); ctx.set_source_rgba(*hx(t[6]), .22 if i % 5 else .45); ctx.stroke()
    ctx.set_source_rgba(*hx(t[7]), .9); ctx.arc(cx, cy, 14, 0, 7); ctx.fill()
    ctx.set_source_rgba(*hx(t[8]), .9); ctx.arc(W*.24, H*.3, 9, 0, 7); ctx.fill()
    brand(ctx, t[5], .5)

DRAW = {"neon": wp_neon, "patrouille": wp_patrouille, "biolum": wp_biolum, "carbone": wp_carbone,
        "arctique": wp_arctique, "synthwave": wp_synthwave, "matrice": wp_matrice, "imperial": wp_imperial,
        "sakura": wp_sakura, "papier": wp_papier}

# ---------------------------------------------------------------- KDE .colors
def rgb(h): return ",".join(str(int(round(v*255))) for v in hx(h))

def colors_file(t):
    tid, name, light, bg, surf, fg, mut, acc, acc2 = t
    alt = mix(bg, fg, .04); view = mix(bg, "#000000", .25) if not light else "#ffffff"
    btn = mix(surf, fg, .06)
    neg, neu, pos = ("#d6334b", "#c98a0a", "#2a9d5a") if light else ("#ff4d6a", "#ffb347", "#3ddc84")
    sel_fg = "#ffffff" if light or acc in ("#2f7bff", "#ff1e2d", "#e8508a", "#2d6cdf", "#ff4fa3") else "#06080c"
    def sec(n, b, a, f, extra=""):
        return f"""[Colors:{n}]
BackgroundAlternate={rgb(a)}
BackgroundNormal={rgb(b)}
DecorationFocus={rgb(acc)}
DecorationHover={rgb(acc2)}
ForegroundActive={rgb(acc)}
ForegroundInactive={rgb(mut)}
ForegroundLink={rgb(acc)}
ForegroundNegative={rgb(neg)}
ForegroundNeutral={rgb(neu)}
ForegroundNormal={rgb(f)}
ForegroundPositive={rgb(pos)}
ForegroundVisited={rgb(acc2)}
{extra}"""
    out = [sec("Window", bg, alt, fg), sec("View", view, mix(view, fg, .04), fg),
           sec("Button", btn, mix(btn, fg, .05), fg), sec("Header", surf, mix(surf, fg, .04), fg),
           sec("Tooltip", surf, surf, fg), sec("Complementary", surf, mix(surf, fg, .04), fg),
           sec("Selection", acc, mix(acc, "#000000", .15), sel_fg)]
    out.append(f"""[General]
ColorScheme={PREFIX}{tid.capitalize()}
Name={NOM} - {name}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={rgb(surf)}
activeBlend={rgb(acc)}
activeForeground={rgb(fg)}
inactiveBackground={rgb(bg)}
inactiveBlend={rgb(mut)}
inactiveForeground={rgb(mut)}
""")
    return "\n".join(out)

# ---------------------------------------------------------------- aperçu bureau
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 1.5*math.pi); ctx.close_path()

def preview(t, wall_png):
    tid, name, light, bg, surf, fg, mut, acc, acc2 = t
    PW, PH = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, PW, PH); c = cairo.Context(s)
    img = cairo.ImageSurface.create_from_png(io.BytesIO(wall_png))
    c.save(); c.scale(PW / W, PH / H); c.set_source_surface(img); c.paint(); c.restore()
    # fenêtre
    x, y, w, h = 300, 120, 680, 420
    c.set_source_rgba(0, 0, 0, .35); rrect(c, x+6, y+10, w, h, 12); c.fill()
    c.set_source_rgb(*hx(bg)); rrect(c, x, y, w, h, 12); c.fill()
    c.save(); rrect(c, x, y, w, h, 12); c.clip()
    c.set_source_rgb(*hx(surf)); c.rectangle(x, y, w, 42); c.fill()
    c.set_source_rgb(*hx(mix(bg, fg, .05))); c.rectangle(x, y+42, 170, h); c.fill()
    c.restore()
    for i, col in enumerate(("#ff5f57", "#febc2e", acc)):
        c.set_source_rgb(*hx(col)); c.arc(x + w - 24 - i*24, y + 21, 7, 0, 7); c.fill()
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(15)
    c.set_source_rgb(*hx(fg)); c.move_to(x + 18, y + 27); c.show_text("Lanceur Windows — Steam / Proton")
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(14)
    for i, lab in enumerate(["Bibliothèque", "Jeux Windows", "Logiciels .exe", "Proton-GE", "Paramètres"]):
        yy = y + 80 + i*40
        if i == 1:
            c.set_source_rgba(*hx(acc), .25 if not light else .18); rrect(c, x+10, yy-24, 150, 34, 8); c.fill()
            c.set_source_rgb(*hx(acc)); c.rectangle(x+10, yy-24, 4, 34); c.fill()
        c.set_source_rgb(*hx(fg if i == 1 else mut)); c.move_to(x + 26, yy - 2); c.show_text(lab)
    for i in range(6):
        cx, cy = x + 190 + (i % 3)*162, y + 64 + (i // 3)*160
        c.set_source_rgb(*hx(mix(bg, fg, .08))); rrect(c, cx, cy, 148, 140, 10); c.fill()
        g = lin(c, cx, cy, cx+148, cy+90, [(0, acc if i % 2 == 0 else acc2, .9), (1, surf, 1)])
        c.set_source(g); rrect(c, cx, cy, 148, 92, 10); c.fill()
        c.set_source_rgb(*hx(fg)); c.set_font_size(13); c.move_to(cx + 10, cy + 114); c.show_text(f"Jeu {i+1}")
        c.set_source_rgb(*hx(mut)); c.set_font_size(11); c.move_to(cx + 10, cy + 130); c.show_text("Proton · DXVK")
    c.set_source_rgb(*hx(acc)); rrect(c, x + w - 150, y + h - 54, 130, 38, 8); c.fill()
    c.set_source_rgb(*hx("#ffffff" if light else "#06080c")); c.set_font_size(14)
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.move_to(x + w - 118, y + h - 29); c.show_text("JOUER  ▶")
    # barre des tâches
    c.set_source_rgba(*hx(surf), .92); rrect(c, 360, PH - 62, PW - 720, 48, 14); c.fill()
    for i in range(7):
        col = acc if i == 0 else (acc2 if i == 3 else mix(surf, fg, .25))
        c.set_source_rgb(*hx(col)); rrect(c, 384 + i*58, PH - 52, 30, 28, 7); c.fill()
    c.set_source_rgb(*hx(acc)); c.rectangle(384, PH - 18, 30, 3); c.fill()
    c.set_source_rgb(*hx(fg)); c.set_font_size(14); c.move_to(PW - 430, PH - 32); c.show_text("06:22")
    buf = io.BytesIO(); s.write_to_png(buf); return buf.getvalue()

# ---------------------------------------------------------------- main
def main():
    os.makedirs(os.path.join(RF, "color-schemes"), exist_ok=True)
    os.makedirs(os.path.join(RF, "wallpapers", NOM), exist_ok=True)
    os.makedirs(os.path.join(RF, SLUG, "themes"), exist_ok=True)
    prev_dir = os.path.join(ROOT, "apercus"); os.makedirs(prev_dir, exist_ok=True)
    index = []; previews = []
    for t in THEMES:
        tid, name, light = t[0], t[1], t[2]
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
        DRAW[tid](ctx, t)
        buf = io.BytesIO(); surf.write_to_png(buf); png = buf.getvalue()
        wp = os.path.join(RF, "wallpapers", NOM, f"{tid}.jpg")
        Image.open(io.BytesIO(png)).convert("RGB").save(wp, quality=90)
        with open(os.path.join(RF, "color-schemes", f"{PREFIX}{tid.capitalize()}.colors"), "w") as f:
            f.write(colors_file(t))
        index.append(f"{tid}|{name}|{PREFIX}{tid.capitalize()}|default|/usr/share/wallpapers/{NOM}/{tid}.jpg")
        p = preview(t, png); previews.append((name, p))
        Image.open(io.BytesIO(p)).convert("RGB").save(os.path.join(prev_dir, f"{tid}.jpg"), quality=88)
        print("ok", name)
    with open(os.path.join(RF, "zionos", "themes", "themes.txt"), "w") as f:
        f.write("\n".join(index) + "\n")
    # planche des 10 aperçus
    cols, tw, th, pad, lab = 2, 960, 540, 28, 56
    rows = math.ceil(len(previews) / cols)
    SW, SH = cols*tw + (cols+1)*pad, rows*(th+lab) + (rows+1)*pad + 90
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, SW, SH); c = cairo.Context(s)
    c.set_source_rgb(*hx("#0c0c10")); c.paint()
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(40); c.set_source_rgb(1, 1, 1); c.move_to(pad, 70); c.show_text(f"{NOM} — 10 esthétiques")
    for i, (name, p) in enumerate(previews):
        x = pad + (i % cols)*(tw + pad); y = 90 + pad + (i // cols)*(th + lab + pad)
        img = cairo.ImageSurface.create_from_png(io.BytesIO(p))
        c.save(); rrect(c, x, y, tw, th, 14); c.clip(); c.scale(tw/1280, th/720)
        c.set_source_surface(img, x*1280/tw, y*720/th); c.paint(); c.restore()
        c.set_font_size(28); c.set_source_rgb(1, 1, 1); c.move_to(x + 4, y + th + 40)
        c.show_text(f"{i+1}. {name}")
        sw = THEMES[i][3:9]
        for k, col in enumerate(sw):
            c.new_path(); c.set_source_rgb(*hx(col)); c.arc(x + tw - 20 - k*34, y + th + 31, 12, 0, 7); c.fill()
            c.set_source_rgba(1, 1, 1, .3); c.set_line_width(1.5); c.new_path(); c.arc(x + tw - 20 - k*34, y + th + 31, 12, 0, 7); c.stroke()
    buf = io.BytesIO(); s.write_to_png(buf)
    Image.open(buf).convert("RGB").save(os.path.join(prev_dir, f"{NOM}-10-esthetiques.jpg"), quality=90)
    print("planche ok")

if __name__ == "__main__":
    main()
