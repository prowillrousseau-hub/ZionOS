# ZionOS

Une distribution Linux gaming (base Arch Linux + KDE Plasma 6) pensée pour faire tourner
**les programmes et jeux Windows** sans configuration, réglée pour un
**Ryzen 7 9800X3D + Radeon RX 9070 XT**.

**Look** : bureau façon Windows (barre des tâches en bas, bouton Démarrer, touche Windows
pour le menu, boutons réduire/agrandir/fermer à droite), en **style Matrix** : pluie de code
en fond d'écran, couleurs vertes, terminal vert sur noir, écran de connexion assorti.

## Ce que fait ZionOS

| Besoin Windows | Ce que ZionOS utilise |
|---|---|
| Double-clic sur un `.exe` / `.msi` / `.bat` | Lanceur ZionOS → Proton-GE (via umu) ou Wine-staging |
| DirectX 9, 10, 11 | DXVK (DirectX traduit en Vulkan) |
| DirectX 12 | VKD3D-Proton |
| Jeux Steam | Steam + Proton / GE-Proton (installé automatiquement) |
| Epic Games, GOG, Amazon | Heroic Games Launcher |
| Battle.net, EA, Ubisoft, Rockstar | Lutris ou Bottles |
| Logiciels Windows (bureautique, utilitaires) | Bottles (environnements isolés) |
| Logiciel qui refuse Wine | Machine virtuelle Windows (QEMU/KVM + virt-manager, TPM pour Windows 11) |
| Pilote graphique AMD | Mesa RADV : pilote libre intégré, souvent plus rapide que sous Windows |
| AMD Adrenalin (OC, ventilateurs, undervolt) | LACT |
| Overlay FPS, mode jeu | MangoHud, GameMode, Gamescope |
| Lire tes disques Windows | NTFS-3G (accès lecture/écriture) |

Thème par défaut : **Matrice**. Les 9 autres esthétiques restent disponibles dans l'appli
« Thèmes ZionOS ». L'appli « Barre des tâches ZionOS » passe de la disposition **Windows 11** (centrée)
à **Windows 10** (à gauche). Aperçus dans `apercus/`.

## Optimisations jeux (automatiques)

| Optimisation | Effet |
|---|---|
| Paquets CachyOS recompilés pour Zen 4/5 (+ noyau linux-cachyos) | système plus rapide sur ton Ryzen 9800X3D (repli automatique sur Arch si indisponible) |
| Ordonnanceur `scx_lavd` en mode Gaming | latence CPU plus faible en jeu |
| NTSYNC | synchronisation Windows native : gros gain sur les jeux gourmands en CPU |
| FSR 4 forcé (Proton) | meilleure qualité d'upscaling, exclusif RX 9000 |
| GameMode (CPU + GPU en performance pendant le jeu) | fréquences maximales automatiques |
| Profil d'énergie Performance au démarrage | pas de bridage |
| zram, BBR, ordonnanceurs disque, cache de shaders 12 Go | moins de saccades, réseau plus stable |
| MangoHud préconfiguré (Maj droite + F12) | FPS, températures, temps d'image |

Appli **ZionOS Turbo** : affiche l'état de chaque optimisation, avec un bouton « Tout à fond ».

## Applis gaming installées

Steam, Heroic, Lutris, Bottles, Cartridges (bibliothèque unique), Prism Launcher (Minecraft),
ProtonUp-Qt, ProtonPlus, Protontricks, Discord, OBS (+ capture Vulkan), GPU Screen Recorder
(replay instantané), Ludusavi (sauvegardes), LACT, Goverlay, AntiMicroX (manettes), Piper (souris),
Solaar (Logitech), OpenRGB (éclairage RGB), et les émulateurs RetroArch, PCSX2, RPCS3, PPSSPP,
Dolphin, Cemu, xemu.

## Ce qui ne marchera PAS (aucune distribution Linux ne le fait)

- **FiveM** : son anti-triche *Adhesive* bloque Wine/Proton sur la quasi-totalité des
  serveurs. **Garde Windows pour FiveM** (double démarrage, prévu par l'installeur).
- **Jeux à anti-triche noyau** : Valorant, Call of Duty, Fortnite, Battlefield 6, EA FC,
  League of Legends, etc.
- **Pilotes Windows** (`.sys`, `.inf`) : ils ne fonctionnent pas sous Linux. ZionOS utilise les pilotes Linux équivalents.
- **Gros logiciels pro récents** (Adobe CC…) : passer par la machine virtuelle Windows.

À vérifier jeu par jeu : protondb.com et areweanticheatyet.com.

## Obtenir l'ISO (gratuit, sans rien installer sur ton PC)

L'ISO se construit sur les serveurs de GitHub.

1. Crée un compte sur github.com si tu n'en as pas.
2. **New repository** → nom `ZionOS` → **Public** → *Create*.
3. **uploading an existing file** → glisse **tout le contenu** du dossier ZionOS
   (y compris le dossier `.github`) → *Commit changes*.
4. Onglet **Actions** → « Construire l'ISO ZionOS » → **Run workflow**.
5. Après environ 30 à 50 min, ouvre l'exécution terminée → **Artifacts** → télécharge `ZionOS-ISO`.

Si tu es déjà sous Linux avec Docker :
```
docker run --rm --privileged -v "$PWD":/build -w /build archlinux:latest bash /build/build.sh
```

## Mettre l'ISO sur une clé USB

Clé de 8 Go minimum, avec **Ventoy** (copie l'ISO sur la clé) ou **Rufus** (mode image DD).
Désactive le *Secure Boot* dans le BIOS, puis démarre sur la clé (F8/F11/F12 selon la carte mère).

## Tester sans rien installer

La clé démarre directement sur le bureau ZionOS (en français, clavier AZERTY). Steam, Wine et les
outils sont déjà là pour tester avant d'installer.

## Installer

Icône **« Installer ZionOS »** sur le bureau :
1. **archinstall** te demande le disque, l'utilisateur et le mot de passe.
   - ⚠️ **Installe sur un SSD séparé de Windows** si possible. « Best-effort default layout » **efface** le disque choisi.
   - Conseillé : Bootloader **Grub**, noyau **linux-zen**, profil **KDE Plasma**, réseau **NetworkManager**, audio **Pipewire**.
2. Ensuite ZionOS installe et règle **tout le reste automatiquement** : pilotes 32/64 bits,
   Wine, Proton, Steam, Lutris, VM Windows, thèmes, détection de Windows dans le menu de démarrage.
3. Au premier démarrage, avec Internet : Bottles, Heroic, ProtonUp-Qt et GE-Proton s'installent tout seuls.

## Une fois installé

- Mettre tout à jour : appli **« Mettre à jour ZionOS »**
- Steam : *Paramètres → Compatibilité →* cocher « Activer Steam Play pour tous les autres titres »
- Options de lancement Steam conseillées : `mangohud gamemoderun %command%`
- Changer de thème : **« Thèmes ZionOS »** ou `zionos-themes synthwave`
- Barre des tâches : **« Barre des tâches ZionOS »** ou `zionos-barre win10` / `zionos-barre win11`

## Contenu du projet

```
build.sh                    construit l'ISO (archiso, profil releng + ZionOS)
.github/workflows/          construction automatique sur GitHub
payload/packages.txt        tous les paquets (les paquets introuvables sont ignorés automatiquement)
payload/postinstall.sh      configuration du système installé
payload/rootfs/             lanceur .exe, réglages jeux, thèmes, fonds d'écran
live/airootfs/              session live + installeur
tools/generer-themes.py     regénère les 10 thèmes
tools/apercu-bureau.py      regénère l'aperçu du bureau
tools/renommer.py           renomme toute la distribution
NOM                         nom actuel de la distribution
```

## Changer le nom de la distribution

```
python3 tools/renommer.py MonNom
```
Tout est renommé d'un coup : commandes, dossiers, ISO, couleurs, logo du fond d'écran.
