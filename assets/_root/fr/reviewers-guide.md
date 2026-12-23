# Guide des testeurs

> Suivez notre parcours de test sous embargo pour évaluer Niri, les thèmes, AppImage et le boot.

## Embargo et fichiers

**Embargo jusqu'au 1 janvier 2027 à 00:00 UTC.:** Écrivez à press@beonux.com avant publication.

- [Guide des testeurs PDF](/downloads/files/beonux-v0.0.1-reviewers-guide.pdf) (couverture Dusk, 2 pages)
- [Source LaTeX (.tex)](/downloads/files/beonux-v0.0.1-reviewers-guide.tex) · [Markdown (.md)](/downloads/files/beonux-v0.0.1-reviewers-guide.md)

## Parcours pratique

Démarrez l'ISO Live dans une VM vierge ou un PC de test. Fermez l'installateur si vous ne voulez pas effacer le disque.

1. Ouvrez Kitty avec **Super + Entrée** et Yazi avec **Super + E**.
2. Ajoutez un navigateur, faites **Super + H** deux fois puis **Super + L** pour voir les largeurs stables.
3. Faites **Super + A** et comparez Dusk et Porcelaine sur le même écran.
4. Comparez une AppImage dans `~/Applications` avec un projet Distrobox.

## Mesurer ce qui compte

Notez le commit, le SHA-256, le profil CPU, la clé USB et le firmware. Chronométrez trois démarrages à froid jusqu'au lanceur prêt. Publiez les trois temps près de notre objectif de 60 secondes. Masquez noms d'hôtes et clés avant de diffuser vos captures.
