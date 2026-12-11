#!/usr/bin/env bash
# =================================================================
#  ZionOS - post-installation (exécuté DANS le système installé)
#  Installe et configure tout automatiquement, rien à faire à la main.
# =================================================================
set -u
P=/opt/zionos/payload
log() { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }

log "Activation du dépôt multilib (32 bits, requis pour Wine/Steam)"
if ! grep -q '^\[multilib\]' /etc/pacman.conf; then
    sed -i '/^#\[multilib\]/,/^#Include/ s/^#//' /etc/pacman.conf
    grep -q '^\[multilib\]' /etc/pacman.conf || printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
fi
sed -i 's/^#ParallelDownloads.*/ParallelDownloads = 10/' /etc/pacman.conf
pacman -Syu --noconfirm

log "Dépôts CachyOS : paquets recompilés pour ton processeur (Zen 4 / Zen 5)"
# Le script officiel CachyOS détecte le CPU et choisit les dépôts les plus optimisés.
# En cas d'échec (serveur injoignable...), on reste sur Arch standard sans rien casser.
CACHY=0
cp /etc/pacman.conf /etc/pacman.conf.avant-cachyos
TMP=$(mktemp -d)
if curl -fsSL --retry 3 https://mirror.cachyos.org/cachyos-repo.tar.xz -o "$TMP/repo.tar.xz" \
   && tar -xf "$TMP/repo.tar.xz" -C "$TMP" \
   && (cd "$TMP/cachyos-repo" && yes | ./cachyos-repo.sh) \
   && grep -q '^\[cachyos' /etc/pacman.conf; then
    CACHY=1
    pacman -Syu --noconfirm
    # réinstalle tout ce qui existe en version optimisée
    pacman -Qqn | pacman -S --noconfirm --needed - 2>/dev/null || true
    echo "CachyOS activé."
else
    echo "CachyOS indisponible : on garde Arch standard (tout fonctionne quand même)."
    cp /etc/pacman.conf.avant-cachyos /etc/pacman.conf
    pacman -Sy
fi
rm -rf "$TMP"

log "Installation des paquets ZionOS"
mapfile -t WANTED < <(sed -e 's/#.*//' -e 's/[[:space:]]//g' "$P/packages.txt" | grep -v '^$' | grep -vx archinstall)
OK=()
for p in "${WANTED[@]}"; do
    if pacman -Si "$p" &>/dev/null || pacman -Sg "$p" &>/dev/null; then OK+=("$p"); else echo "ignoré (introuvable) : $p"; fi
done
pacman -S --needed --noconfirm "${OK[@]}" || {
    echo "Installation groupée refusée, passage paquet par paquet..."
    for p in "${OK[@]}"; do pacman -S --needed --noconfirm "$p" || echo "ÉCHEC : $p"; done
}
if [[ $CACHY == 1 ]]; then
    log "Extras CachyOS (réglages système, règles manettes, Proton-CachyOS)"
    for p in cachyos-settings game-devices-udev proton-cachyos; do
        pacman -S --needed --noconfirm "$p" || echo "ignoré : $p"
    done
fi

log "Fichiers ZionOS (lanceur .exe, thèmes, réglages jeux)"
cp -rT "$P/rootfs" /
chmod 755 /usr/local/bin/zionos-*
sysctl --system &>/dev/null || true

log "Clavier français"
[[ -f /etc/vconsole.conf ]] || echo 'KEYMAP=fr-latin9' > /etc/vconsole.conf
for h in /home/*/; do
    u=$(basename "$h"); id "$u" &>/dev/null || continue
    mkdir -p "$h/.config"
    [[ -f "$h/.config/kxkbrc" ]] || cp /etc/skel/.config/kxkbrc "$h/.config/"
    chown -R "$u:$u" "$h/.config"
    mkdir -p "$h/.config/MangoHud"
    [[ -f "$h/.config/MangoHud/MangoHud.conf" ]] || cp /etc/skel/.config/MangoHud/MangoHud.conf "$h/.config/MangoHud/"
    chown -R "$u:$u" "$h/.config"
    usermod -aG libvirt,video,input,gamemode "$u" 2>/dev/null
done

log "Services"
en() { systemctl list-unit-files "$1" &>/dev/null && systemctl enable "$1" 2>/dev/null && echo "activé : $1"; }
en sddm.service
en NetworkManager.service
en bluetooth.service
en libvirtd.socket
en lactd.service
en zionos-firstboot.service
en power-profiles-daemon.service
en zionos-performance.service
en scx_loader.service              # ordonnanceur jeux scx_lavd
en systemd-oomd.service
en fstrim.timer                    # entretien des SSD
systemctl disable iwd.service systemd-networkd.service scx.service ananicy-cpp.service 2>/dev/null || true

log "Noyau optimisé jeux + double démarrage Windows"
if [[ -f /etc/default/grub ]]; then
    # noyau CachyOS (ordonnanceur BORE, optimisé Zen) si dispo, sinon linux-zen
    if [[ $CACHY == 1 ]] && pacman -S --needed --noconfirm linux-cachyos linux-cachyos-headers; then
        echo "Noyau linux-cachyos installé."
    else
        pacman -S --needed --noconfirm linux-zen linux-zen-headers
    fi
    pacman -S --needed --noconfirm os-prober
    sed -i 's/^#\?GRUB_DISABLE_OS_PROBER=.*/GRUB_DISABLE_OS_PROBER=false/' /etc/default/grub
    grep -q '^GRUB_DISABLE_OS_PROBER' /etc/default/grub || echo 'GRUB_DISABLE_OS_PROBER=false' >> /etc/default/grub
    sed -i 's/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=5/' /etc/default/grub
    # pas de watchdog (latence), démarrage silencieux
    grep -q 'nowatchdog' /etc/default/grub || sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT="/&nowatchdog quiet splash /' /etc/default/grub
    grub-mkconfig -o /boot/grub/grub.cfg
else
    echo "Chargeur systemd-boot : noyau choisi dans archinstall conservé."
    echo "(Windows est détecté s'il est sur la même partition EFI.)"
fi

log "ZionOS est installé."
