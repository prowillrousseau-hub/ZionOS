#!/usr/bin/env python3
"""Renomme toute la distribution en une commande.
Usage : python3 tools/renommer.py NouveauNomOS
Le nom actuel est lu dans le fichier NOM. Les thèmes sont regénérés ensuite.
"""
import os, re, sys, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) != 2 or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{1,20}", sys.argv[1]):
    sys.exit("Usage : python3 tools/renommer.py NouveauNom   (lettres et chiffres, sans espace)")

def forms(nom):
    court = nom[:-2] if nom.upper().endswith("OS") and len(nom) > 3 else nom
    return {"nom": nom, "upper": nom.upper(), "slug": nom.lower(),
            "prefix": court[:1].upper() + court[1:].lower()}

old = forms(open(os.path.join(ROOT, "NOM")).read().strip())
new = forms(sys.argv[1])
if old["nom"] == new["nom"]:
    sys.exit("C'est déjà le nom actuel.")

# anciens fichiers générés (recréés par le générateur)
share = os.path.join(ROOT, "payload", "rootfs", "usr", "share")
shutil.rmtree(os.path.join(share, "wallpapers", old["nom"]), ignore_errors=True)
shutil.rmtree(os.path.join(share, "color-schemes"), ignore_errors=True)
shutil.rmtree(os.path.join(ROOT, "apercus"), ignore_errors=True)

def swap(s):
    s = s.replace(old["nom"], new["nom"]).replace(old["upper"], new["upper"]).replace(old["slug"], new["slug"])
    return re.sub(re.escape(old["prefix"]) + r"(?=[A-Z][a-zé])", new["prefix"], s)

for dp, dn, fn in os.walk(ROOT):
    if ".git" in dp.split(os.sep): continue
    for f in fn:
        if f.endswith((".jpg", ".png", ".zip")) or f == "renommer.py": continue
        p = os.path.join(dp, f)
        try: s = open(p, encoding="utf-8").read()
        except UnicodeDecodeError: continue
        t = swap(s)
        if t != s: open(p, "w", encoding="utf-8").write(t)
for dp, dn, fn in os.walk(ROOT, topdown=False):
    for n in fn + dn:
        m = swap(n)
        if m != n: os.rename(os.path.join(dp, n), os.path.join(dp, m))

open(os.path.join(ROOT, "NOM"), "w").write(new["nom"] + "\n")
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "generer-themes.py")], check=True)
print(f"Renommé : {old['nom']} -> {new['nom']}")
