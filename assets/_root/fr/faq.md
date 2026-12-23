# FAQ presse

> Réponses claires aux cinq questions clés posées par les journalistes sur Beonux OS.

Version imprimable : [FAQ PDF](/downloads/files/beonux-faq.pdf) · [TeX](/downloads/files/beonux-faq.tex) · [Markdown](/downloads/files/beonux-faq.md).

## Pourquoi essayer face à Arch ou CachyOS ?

Testez d'abord le bureau fluide Niri. Ouvrez une troisième fenêtre sans écraser les deux autres. Beonux sépare aussi l'OS de base des outils de vos projets.

## Où vont mes apps ?

Placez vos AppImages sûres dans `~/Applications`. Les apps XDG rangent leurs réglages dans `~/.config` et `~/.local/share`. Pour pacman ou AUR, utilisez un conteneur Arch Distrobox.

## Puis-je revenir en arrière ?

Beonux vise un retour auto sur l'ancien slot après trois échecs de boot. `beonux-health.service` contrôle les services clés avant de valider. Gardez toujours une copie à part de vos fichiers perso.

## Le bureau appelle-t-il le web ?

Le premier login tourne hors ligne sans appel réseau. Le serveur IA en option écoute juste sur `127.0.0.1:11434`. Contrôlez toujours `ss -tulnp` et le trafic sortant sur votre poste de test.

## Que veut dire post-quantique ici ?

OpenSSH préfère `mlkem768x25519-sha256` face aux serveurs récents. Les serveurs anciens gardent un repli X25519. Le disque et les autres apps utilisent leurs propres défenses.
