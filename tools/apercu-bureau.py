#!/usr/bin/env python3
"""Aperçu du bureau façon Windows 11 (style Matrix) avec le menu Démarrer ouvert.
Maquette indicative : le vrai rendu est celui de KDE Plasma avec ces réglages."""
import os, math, io
import cairocffi as cairo
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOM = open(os.path.join(ROOT, "NOM")).read().strip()
WALL = os.path.join(ROOT, "payload", "rootfs", "usr", "share", "wallpapers", NOM, "matrice.jpg")
W, H = 1920, 1080
BG, SURF, FG, MUT, ACC, ACC2 = "#020803", "#081a0b", "#c9ffd2", "#4f8f5a", "#22ff55", "#a8ff3e"

def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def font(c, size, bold=False, mono=False):
    c.select_font_face("DejaVu Sans Mono" if mono else "Inter", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def text(c, x, y, s, col=FG, a=1):
    c.set_source_rgba(*hx(col), a); c.move_to(x, y); c.show_text(s); c.new_path()
def glowbox(c, x, y, w, h, r, col, a=.35):
    for k in range(6, 0, -1):
        c.set_source_rgba(*hx(col), a/(k*2.2)); rr(c, x-k*2, y-k*2, w+k*4, h+k*4, r+k*2); c.fill()

# --- icônes simples (génériques) ---
def ico_start(c, x, y, s):
    c.new_path()
    glowbox(c, x, y, s, s, s*.22, ACC, .5)
    c.set_source_rgb(*hx("#03170a")); rr(c, x, y, s, s, s*.22); c.fill()
    c.set_source_rgb(*hx(ACC)); c.set_line_width(s*.06); rr(c, x, y, s, s, s*.22); c.stroke()
    c.set_source_rgb(*hx("#d9ffe0")); c.set_line_width(s*.12); c.set_line_join(cairo.LINE_JOIN_MITER)
    c.move_to(x+s*.28, y+s*.28); c.line_to(x+s*.72, y+s*.28); c.line_to(x+s*.28, y+s*.72); c.line_to(x+s*.72, y+s*.72); c.stroke()
def ico_folder(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#1f7a35")); rr(c, x, y+s*.18, s*.45, s*.2, s*.05); c.fill()
    c.set_source_rgb(*hx(ACC)); rr(c, x, y+s*.28, s, s*.62, s*.08); c.fill()
def ico_globe(c, x, y, s):
    c.new_path()
    cx, cy, r = x+s/2, y+s/2, s*.44
    c.set_source_rgb(*hx("#0b3a18")); c.arc(cx, cy, r, 0, 7); c.fill()
    c.set_source_rgb(*hx(ACC)); c.set_line_width(s*.06); c.arc(cx, cy, r, 0, 7); c.stroke()
    c.save(); c.translate(cx, cy); c.scale(.45, 1); c.arc(0, 0, r, 0, 7); c.restore(); c.stroke()
    c.move_to(cx-r, cy); c.line_to(cx+r, cy); c.stroke()
def ico_pad(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx(ACC2)); rr(c, x, y+s*.25, s, s*.5, s*.24); c.fill()
    c.set_source_rgb(*hx(BG)); c.rectangle(x+s*.18, y+s*.45, s*.22, s*.08); c.rectangle(x+s*.25, y+s*.38, s*.08, s*.22); c.fill()
    for dx, dy in ((.7, .42), (.8, .55)): c.arc(x+s*dx, y+s*dy, s*.05, 0, 7); c.fill()
def ico_store(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#13c49a")); rr(c, x+s*.1, y+s*.1, s*.8, s*.8, s*.18); c.fill()
    c.set_source_rgb(*hx(BG)); font(c, s*.5, True); c.move_to(x+s*.32, y+s*.68); c.show_text("H")
def ico_term(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#000000")); rr(c, x, y+s*.08, s, s*.84, s*.14); c.fill()
    c.set_source_rgb(*hx(ACC)); c.set_line_width(s*.05); rr(c, x, y+s*.08, s, s*.84, s*.14); c.stroke()
    font(c, s*.4, True, True); c.move_to(x+s*.16, y+s*.64); c.show_text(">_")
def ico_palette(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#d9ffe0")); c.arc(x+s/2, y+s/2, s*.44, 0, 7); c.fill()
    for i, col in enumerate((ACC, "#ff4fa3", "#00e5ff", "#d4af37")):
        a = i*1.3 + .6; c.set_source_rgb(*hx(col)); c.arc(x+s/2+math.cos(a)*s*.24, y+s/2+math.sin(a)*s*.24, s*.09, 0, 7); c.fill()
def ico_bottle(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#5aa0ff")); rr(c, x+s*.38, y, s*.24, s*.3, s*.05); c.fill(); rr(c, x+s*.2, y+s*.25, s*.6, s*.72, s*.16); c.fill()
def ico_chip(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#ff3b3b")); rr(c, x+s*.15, y+s*.15, s*.7, s*.7, s*.1); c.fill()
    c.set_source_rgb(*hx(BG)); font(c, s*.26, True); c.move_to(x+s*.24, y+s*.6); c.show_text("GPU")
def ico_trash(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx("#6fbf80")); c.rectangle(x+s*.22, y+s*.25, s*.56, s*.7); c.fill(); c.rectangle(x+s*.14, y+s*.14, s*.72, s*.08); c.fill()
def ico_gear(c, x, y, s):
    c.new_path()
    c.set_source_rgb(*hx(MUT)); c.arc(x+s/2, y+s/2, s*.36, 0, 7); c.fill()
    c.set_source_rgb(*hx(BG)); c.arc(x+s/2, y+s/2, s*.14, 0, 7); c.fill()

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
img = cairo.ImageSurface.create_from_png(io.BytesIO(_png := (lambda p: (lambda b: (Image.open(p).resize((W, H)).save(b, "PNG"), b.getvalue())[1])(io.BytesIO()))(WALL)))
c.set_source_surface(img); c.paint()

# --- icônes du bureau ---
font(c, 13)
for i, (fn, lab) in enumerate(((ico_trash, "Corbeille"), (ico_pad, "Steam"), (ico_store, "Heroic"), (ico_palette, "Thèmes"))):
    x, y = 34, 30 + i*112
    fn(c, x+14, y, 52); c.new_path(); font(c, 13)
    c.set_source_rgba(0, 0, 0, .55)
    tw = c.text_extents(lab)[2]; rr(c, x+40-tw/2-6, y+60, tw+12, 22, 5); c.fill()
    text(c, x+40-tw/2, y+76, lab, "#eaffea")

# --- fenêtre terminal ---
x, y, w, h = 1180, 140, 640, 380
c.set_source_rgba(0, 0, 0, .5); rr(c, x+8, y+14, w, h, 10); c.fill()
c.set_source_rgba(*hx("#000602"), .93); rr(c, x, y, w, h, 10); c.fill()
c.set_source_rgb(*hx(SURF)); c.save(); rr(c, x, y, w, h, 10); c.clip(); c.rectangle(x, y, w, 38); c.fill(); c.restore()
font(c, 13, True); text(c, x+16, y+24, "joueur@zion : ~ — Konsole")
c.set_line_width(2)
bx = x+w-34; c.set_source_rgb(*hx("#ff6b6b")); c.move_to(bx-6, y+13); c.line_to(bx+6, y+25); c.move_to(bx+6, y+13); c.line_to(bx-6, y+25); c.stroke()
c.set_source_rgb(*hx(FG)); c.rectangle(bx-50, y+13, 12, 12); c.stroke(); c.move_to(bx-100, y+20); c.line_to(bx-88, y+20); c.stroke()
font(c, 15, mono=True)
lines = [("joueur@zion:~$ ", "fastfetch"), ("", ""),
         ("   ZZZZZZZZZ   OS   : ", NOM + " (Arch Linux)"), ("        ZZZ    Noyau: ", "linux-zen"),
         ("      ZZZ      CPU  : ", "AMD Ryzen 7 9800X3D"), ("    ZZZ        GPU  : ", "AMD Radeon RX 9070 XT"),
         ("  ZZZZZZZZZ    Pilote: ", "Mesa RADV (Vulkan)"), ("               Compat: ", "Proton-GE · Wine · DXVK"),
         ("", ""), ("joueur@zion:~$ ", "▌")]
for i, (a, b) in enumerate(lines):
    text(c, x+18, y+70+i*28, a, ACC); text(c, x+18+c.text_extents(a)[4], y+70+i*28, b, "#eaffea")

# --- menu Démarrer (Kickoff) ---
mw, mh = 720, 600; mx, my = W/2 - mw/2 - 120, H - 56 - 14 - mh
glowbox(c, mx, my, mw, mh, 14, ACC, .25)
c.set_source_rgba(*hx("#031006"), .97); rr(c, mx, my, mw, mh, 14); c.fill()
c.set_source_rgba(*hx(ACC), .5); c.set_line_width(1.2); rr(c, mx, my, mw, mh, 14); c.stroke()
c.set_source_rgb(*hx(ACC)); c.arc(mx+40, my+40, 20, 0, 7); c.fill()
font(c, 20, True); text(c, mx+31, my+47, "J", BG)
font(c, 16, True); text(c, mx+72, my+46, "joueur")
c.set_source_rgba(*hx(SURF), 1); rr(c, mx+250, my+20, mw-270, 40, 10); c.fill()
c.set_source_rgba(*hx(ACC), .6); rr(c, mx+250, my+20, mw-270, 40, 10); c.stroke()
font(c, 15); text(c, mx+270, my+46, "Rechercher une application, un fichier...", MUT)
cats = ["Favoris", "Toutes les applications", "Jeux", "Internet", "Multimédia", "Bureautique", "Système", "Utilitaires", "Windows (Wine)"]
font(c, 15)
for i, cat in enumerate(cats):
    yy = my + 104 + i*44
    if i == 0:
        c.set_source_rgba(*hx(ACC), .18); rr(c, mx+14, yy-26, 220, 38, 8); c.fill()
        c.set_source_rgb(*hx(ACC)); c.rectangle(mx+14, yy-22, 3, 30); c.fill()
    text(c, mx+34, yy, cat, FG if i == 0 else MUT)
c.set_source_rgba(*hx(ACC), .15); c.rectangle(mx+244, my+78, 1, mh-150); c.fill()
apps = [(ico_pad, "Steam"), (ico_store, "Heroic"), (ico_bottle, "Bottles"), (ico_globe, "Firefox"),
        (ico_folder, "Fichiers"), (ico_term, "Konsole"), (ico_chip, "LACT"), (ico_palette, "Thèmes"),
        (ico_pad, "Lutris"), (ico_gear, "Paramètres"), (ico_term, "Mise à jour"), (ico_bottle, "VM Windows")]
for i, (fn, lab) in enumerate(apps):
    col, row = i % 4, i // 4
    ax, ay = mx + 270 + col*108, my + 92 + row*124
    if i == 0:
        c.set_source_rgba(*hx(ACC), .12); rr(c, ax-6, ay-8, 100, 112, 10); c.fill()
    fn(c, ax+22, ay, 50); c.new_path()
    font(c, 13); tw = c.text_extents(lab)[2]; text(c, ax+44-tw/2, ay+82, lab)
c.set_source_rgba(*hx(ACC), .15); c.rectangle(mx, my+mh-64, mw, 1); c.fill()
font(c, 14)
text(c, mx+34, my+mh-26, "Applications", ACC); text(c, mx+150, my+mh-26, "Emplacements", MUT)
for i, lab in enumerate(("Éteindre", "Redémarrer", "Veille")):
    tw = c.text_extents(lab)[2]; text(c, mx+mw-30-tw-i*130 + (0 if i == 0 else 0), my+mh-26, lab, FG if i == 0 else MUT)

# --- barre des tâches façon Windows 11 ---
ty = H - 56
c.set_source_rgba(*hx("#010603"), .93); c.rectangle(0, ty, W, 56); c.fill()
c.set_source_rgba(*hx(ACC), .35); c.rectangle(0, ty, W, 1); c.fill()
items = [ico_start, ico_folder, ico_globe, ico_pad, ico_store, ico_term, ico_palette]
total = len(items)*52; sx = W/2 - total/2
for i, fn in enumerate(items):
    ix = sx + i*52
    if i == 0:
        c.set_source_rgba(*hx(ACC), .16); rr(c, ix-4, ty+6, 46, 44, 8); c.fill()
    fn(c, ix+5, ty+12, 32); c.new_path()
    if i in (0, 5):
        c.set_source_rgb(*hx(ACC)); rr(c, ix+12, ty+50, 14, 3, 1.5); c.fill()
font(c, 13)
text(c, W-170, ty+24, "06:22", FG); text(c, W-170, ty+44, "11/12/2026", FG)
c.set_source_rgb(*hx(FG)); c.set_line_width(2); c.new_path()
for k in range(3):  # wifi
    c.new_sub_path(); c.arc(W-250, ty+38, 6+k*6, -2.3, -.85); c.stroke()
c.new_path()
c.move_to(W-212, ty+28); c.line_to(W-206, ty+28); c.line_to(W-198, ty+21); c.line_to(W-198, ty+41); c.line_to(W-206, ty+34); c.line_to(W-212, ty+34); c.close_path(); c.fill()
c.set_source_rgba(*hx(MUT), .7); c.rectangle(W-8, ty+8, 1, 40); c.fill()
font(c, 12); text(c, 24, ty+34, "» Touche Windows = menu Démarrer", MUT)

out = os.path.join(ROOT, "apercus", f"{NOM}-bureau.jpg")
os.makedirs(os.path.dirname(out), exist_ok=True)
b = io.BytesIO(); s.write_to_png(b); Image.open(b).convert("RGB").save(out, quality=92)
print(out)
