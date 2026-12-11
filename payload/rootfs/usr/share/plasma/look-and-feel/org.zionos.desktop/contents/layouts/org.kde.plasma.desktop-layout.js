// ZionOS - bureau façon Windows, style Matrix
// STYLE : "win11" = bouton Démarrer + icônes centrés, "win10" = à gauche
var STYLE = "win11";
var ICONE = "/usr/share/zionos/demarrer.svg";
var FOND = "file:///usr/share/wallpapers/ZionOS/matrice.jpg";

// Fond d'écran de tous les bureaux
var bureaux = desktops();
for (var i = 0; i < bureaux.length; i++) {
    bureaux[i].wallpaperPlugin = "org.kde.image";
    bureaux[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    bureaux[i].writeConfig("Image", FOND);
}

// On repart d'une barre vide
var anciens = panels();
for (var j = 0; j < anciens.length; j++) { anciens[j].remove(); }

var barre = new Panel;
barre.location = "bottom";
barre.height = 2 * Math.ceil(gridUnit * 2.5 / 2);
try { barre.floating = false; } catch (e) {}
try { barre.lengthMode = "fill"; } catch (e) {}

if (STYLE === "win11") { barre.addWidget("org.kde.plasma.panelspacer"); }

// Bouton Démarrer (touche Windows = ouvre le menu)
var menu = barre.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", ICONE);
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

// Applis épinglées + fenêtres ouvertes
var taches = barre.addWidget("org.kde.plasma.icontasks");
taches.currentConfigGroup = ["General"];
taches.writeConfig("launchers", ["applications:org.kde.dolphin.desktop", "applications:firefox.desktop", "applications:steam.desktop", "applications:com.heroicgameslauncher.hgl.desktop", "applications:page.kramo.Cartridges.desktop", "applications:com.discordapp.Discord.desktop", "applications:org.kde.konsole.desktop", "applications:zionos-themes.desktop"]);
if (STYLE === "win11") { taches.writeConfig("fill", "false"); }

if (STYLE === "win11") { barre.addWidget("org.kde.plasma.panelspacer"); }

// Zone de notification, horloge avec date, coin "afficher le bureau"
barre.addWidget("org.kde.plasma.systemtray");
var horloge = barre.addWidget("org.kde.plasma.digitalclock");
horloge.currentConfigGroup = ["Appearance"];
horloge.writeConfig("showDate", "true");
horloge.writeConfig("dateDisplayFormat", "BelowTime");
horloge.writeConfig("dateFormat", "shortDate");
barre.addWidget("org.kde.plasma.showdesktop");
