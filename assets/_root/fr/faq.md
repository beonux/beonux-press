# FAQ presse

> Réponses claires aux questions posées par les journalistes sur Beonux OS.

Version imprimable : [FAQ PDF](/downloads/files/beonux-faq.pdf) · [TeX](/downloads/files/beonux-faq.tex) · [Markdown](/downloads/files/beonux-faq.md).

## Pourquoi essayer face à Arch ou CachyOS ?

Testez d’abord le bureau à fenêtres défilantes. Ouvrez une troisième fenêtre sans écraser les deux autres. Beonux sépare aussi le système de vos outils.

## Où vont mes apps ?

Placez vos AppImages sûres dans `~/Applications`. Les apps XDG rangent leurs réglages dans `~/.config` et `~/.local/share`. Pour pacman ou AUR, utilisez un conteneur Arch Distrobox.

## Comment se passent les mises à jour ?

Une mise à jour s’installe à côté de la version en service, et seulement à la demande. Si une nouvelle version ne démarre pas, l’ordinateur lance la précédente. Nous l’avons testé dans des machines virtuelles. Gardez une sauvegarde à part de vos fichiers.

## Que manque-t-il à la 0.0.1 ?

Il n’y a ni navigateur web ni lecteur d’écran. Les cartes NVIDIA ne sont pas encore prises en charge. Steam et les autres apps qui ont besoin de l’ancien affichage X11 ne s’ouvrent pas.

On ne peut pas encore partager son écran en visio, ni taper en chinois, en japonais ou en coréen. Le système parle anglais et français, et aucune autre langue pour l’instant.

## Le bureau appelle-t-il le web ?

La première session s’ouvre hors ligne. S’il y a un réseau, Beonux règle son heure en ligne et cherche ses mises à jour sur GitHub. La météo reste éteinte tant que vous ne l’activez pas. Elle vient alors d’Open-Meteo.

Les apps viennent de Flathub, tout comme leur liste après la première session. Les services de musique ne servent que pour les paroles ou les pochettes animées, si vous les activez.

L’assistant est éteint tant que vous ne l’installez pas, et son modèle tourne sur votre ordinateur. Contrôlez toujours `ss -tulnp` et le trafic sortant.

## Que veut dire post-quantique ici ?

OpenSSH préfère `mlkem768x25519-sha256` face aux serveurs récents. Les serveurs anciens gardent un repli X25519. Le disque et les autres apps utilisent leurs propres défenses.
