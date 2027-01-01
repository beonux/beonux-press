# Fiche technique

> Vérifiez vite les faits clés de Beonux OS 0.0.1, ses processeurs et sa sécurité.

## Formats à télécharger

- [Fiche technique PDF](/downloads/files/beonux-v0.0.1-fact-sheet.pdf) (A4, 1 page)
- [Source LaTeX (.tex)](/downloads/files/beonux-v0.0.1-fact-sheet.tex) · [Markdown (.md)](/downloads/files/beonux-v0.0.1-fact-sheet.md)

## Le socle en bref

Beonux vous laisse changer vos outils tout en gardant un cœur stable.

| Domaine | Choix technique | Points à tester |
| --- | --- | --- |
| Cœur fixe | Arch, noyau CachyOS, EROFS + `dm-verity` `/usr`, Btrfs `/home` et `/var` | Montage verity actif, hash racine, LUKS2 |
| Bureau fluide | Notre gestionnaire de fenêtres sous Wayland, Beonux Shell (Dusk & Porcelaine), Beonux Icons, Terminal, Fichiers | Échelle écran, clavier, veille et reprise |
| Vos apps | AppImages dans `~/Applications`, outils Arch dans Distrobox avec Podman | Chemins XDG et accès au dossier perso |

## Matériel et reprise

Beonux 0.0.1 tient en une seule image, `beonux-v3_0.0.1.raw.zst`. Elle est faite pour la plupart des PC Intel et AMD. Les cartes NVIDIA ne sont pas encore prises en charge. Les Mac Intel ne sont pas encore testés.

L'objectif Live USB vise un bureau prêt en 60 secondes. Testez chaque Mac Intel à part et validez le retour A/B sur panne forcée.

## Vie privée et sécurité

OpenSSH préfère `mlkem768x25519-sha256` avec repli sûr. Le démarrage vise zéro port ouvert (`ss -tulnp`) sous pare-feu `nftables`. L'assistant est éteint tant que vous ne l'installez pas, et son modèle tourne sur votre ordinateur.
