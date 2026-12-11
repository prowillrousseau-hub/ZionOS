#!/usr/bin/env bash
# =================================================================
#  ZionOS - construction de l'ISO
#  Se lance dans un conteneur Arch Linux (GitHub Actions le fait
#  tout seul). Usage manuel sous Linux avec Docker :
#    docker run --rm --privileged -v "$PWD":/build -w /build \
#        archlinux:latest bash /build/build.sh
# =================================================================
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROFILE=/tmp/zionos-profile
WORK=/tmp/zionos-work
OUT="$SRC/out"

log() { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }

enable_multilib() {  # $1 = fichier pacman.conf
    if ! grep -q '^\[multilib\]' "$1"; then
        sed -i '/^#\[multilib\]/,/^#Include/ s/^#//' "$1"
        grep -q '^\[multilib\]' "$1" || printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> "$1"
    fi
}

log "Préparation du conteneur"
enable_multilib /etc/pacman.conf
pacman-key --init
pacman-key --populate archlinux
pacman -Syu --noconfirm --needed archiso

log "Copie du profil de base (releng)"
rm -rf "$PROFILE" "$WORK"
cp -r /usr/share/archiso/configs/releng "$PROFILE"
enable_multilib "$PROFILE/pacman.conf"

log "Filtrage de la liste des paquets"
mapfile -t WANTED < <(sed -e 's/#.*//' -e 's/[[:space:]]//g' "$SRC/payload/packages.txt" | grep -v '^$')
OK=() ; MISSING=()
for p in "${WANTED[@]}"; do
    if pacman -Si "$p" &>/dev/null || pacman -Sg "$p" &>/dev/null; then OK+=("$p"); else MISSING+=("$p"); fi
done
[[ ${#MISSING[@]} -gt 0 ]] && echo "AVERTISSEMENT - paquets introuvables ignorés : ${MISSING[*]}"
printf '%s\n' "${OK[@]}" >> "$PROFILE/packages.x86_64"
sort -u -o "$PROFILE/packages.x86_64" "$PROFILE/packages.x86_64"

log "Réseau : NetworkManager à la place d'iwd / systemd-networkd"
W="$PROFILE/airootfs/etc/systemd/system"
rm -f "$W"/multi-user.target.wants/iwd.service \
      "$W"/multi-user.target.wants/systemd-networkd.service \
      "$W"/sockets.target.wants/systemd-networkd.socket \
      "$W"/network-online.target.wants/systemd-networkd-wait-online.service

log "Ajout des fichiers ZionOS"
cp -rT "$SRC/payload/rootfs" "$PROFILE/airootfs"          # couche Windows, thèmes, outils
cp -rT "$SRC/live/airootfs"  "$PROFILE/airootfs"          # spécifique au live (session, installeur)
mkdir -p "$PROFILE/airootfs/opt/zionos"
cp -r "$SRC/payload" "$PROFILE/airootfs/opt/zionos/payload"  # copié sur le disque à l'installation

log "Activation des services du live"
mkdir -p "$W/multi-user.target.wants" "$W/graphical.target.wants"
ln -sf /usr/lib/systemd/system/graphical.target        "$W/default.target"
ln -sf /usr/lib/systemd/system/sddm.service            "$W/display-manager.service"
ln -sf /usr/lib/systemd/system/NetworkManager.service  "$W/multi-user.target.wants/NetworkManager.service"
ln -sf /etc/systemd/system/zionos-live-user.service    "$W/multi-user.target.wants/zionos-live-user.service"

log "Personnalisation de profiledef.sh"
P="$PROFILE/profiledef.sh"
sed -i -e 's/^iso_name=.*/iso_name="zionos"/' \
       -e 's/^iso_label=.*/iso_label="ZIONOS_$(date +%Y%m)"/' \
       -e 's/^iso_publisher=.*/iso_publisher="ZionOS"/' \
       -e 's/^iso_application=.*/iso_application="ZionOS Live - Linux gaming avec compatibilite Windows"/' "$P"
{
  echo 'file_permissions+=(["/etc/sudoers.d/zionos-live"]="0:0:440")'
  for f in "$SRC"/payload/rootfs/usr/local/bin/* "$SRC"/live/airootfs/usr/local/bin/*; do
    echo "file_permissions+=([\"/usr/local/bin/$(basename "$f")\"]=\"0:0:755\")"
  done
  echo 'file_permissions+=(["/opt/zionos/payload/postinstall.sh"]="0:0:755")'
} >> "$P"

log "Construction de l'ISO (20 à 40 min)"
mkdir -p "$OUT"
mkarchiso -v -w "$WORK" -o "$OUT" "$PROFILE"
log "Terminé :"
ls -lh "$OUT"
