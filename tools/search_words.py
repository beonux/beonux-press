"""The words that the search index needs: endings, words that count for nothing, and words that mean the same."""

# Stemming rules, longest suffix first; the first suffix that leaves at
# least MIN_STEM letters is replaced, then a final "e" is dropped. Light
# on purpose: it only has to make a query and a page agree, and the same
# table runs in the browser.
MIN_STEM = 3
STEM = {
    "en": [
        ["ational", "at"],
        ["ations", "at"],
        ["ation", "at"],
        ["ments", ""],
        ["ment", ""],
        ["ness", ""],
        ["ingly", ""],
        ["ings", ""],
        ["ing", ""],
        ["ied", "y"],
        ["ies", "y"],
        ["edly", ""],
        ["ed", ""],
        ["ers", ""],
        ["er", ""],
        ["ly", ""],
        ["es", ""],
        ["s", ""],
    ],
    "fr": [
        ["issements", "ir"],
        ["issement", "ir"],
        ["ications", "i"],
        ["ication", "i"],
        ["ations", "at"],
        ["ation", "at"],
        ["ements", "e"],
        ["ement", "e"],
        ["euses", ""],
        ["euse", ""],
        ["eurs", ""],
        ["eur", ""],
        ["iques", ""],
        ["ique", ""],
        ["ables", ""],
        ["able", ""],
        ["ees", ""],
        ["ee", ""],
        ["er", ""],
        ["ez", ""],
        ["es", ""],
        ["s", ""],
    ],
}
STOP = {
    "en": """a about after again all also an and any are as at be because been before
being both but by can could did do does doing done each either every for from had
has have having here how i if in into is it its just me more most my no nor not of
on once only or other our out over own same should so some such than that the their
them then there these they this those through to too under until up very was we
were what when where which while who whom why will with would you your yours""".split(),
    "fr": """a afin ai aie au aux avec avez avoir ce ceci cela celle celui ces cet cette
comme comment dans de des donc dont du elle en est et etre eux il ils je la le les
leur leurs lui ma mais me meme mes moi mon ne ni nos notre nous on ou par pas peut
plus pour qu que quel quelle quelles quels qui sa sans se ses si son sont sur ta te
tes toi ton tous tout tu un une vos votre vous y faire fait faut quoi""".split(),
}
# Small developer vocabulary, applied to the stems both ways.
SYNONYMS = {
    "en": [
        ["auth", "authentication", "authenticate", "key", "token", "bearer", "credential"],
        ["install", "setup", "add", "download"],
        ["error", "fault", "failure", "exception", "fail"],
        ["config", "configure", "configuration", "setting", "option"],
        ["rotate", "renew", "replace", "revoke"],
        ["delete", "remove"],
        ["publish", "create", "upload", "put"],
        ["search", "find", "query", "look"],
        ["language", "locale", "translation", "translate", "i18n"],
        ["colour", "color", "palette", "token"],
        ["sdk", "library", "client", "package"],
        ["app", "application", "desktop", "cli"],
        ["limit", "throttle", "quota", "429"],
        ["changelog", "release", "version", "changes"],
        ["endpoint", "route", "path", "api"],
        ["offline", "sync"],
        ["shortcut", "keyboard", "key"],
        ["ai", "answer", "ask", "assistant", "llm"],
        ["markdown", "md", "copy"],
    ],
    "fr": [
        ["auth", "authentification", "authentifier", "cle", "jeton", "bearer"],
        ["installer", "installation", "mise", "place", "ajouter", "telecharger"],
        ["erreur", "echec", "exception", "panne"],
        ["configurer", "configuration", "reglage", "option", "parametre"],
        ["renouveler", "renouvellement", "remplacer", "revoquer"],
        ["supprimer", "suppression", "retirer"],
        ["publier", "creer", "envoyer", "put"],
        ["chercher", "recherche", "trouver", "requete"],
        ["langue", "locale", "traduction", "traduire"],
        ["couleur", "palette", "jeton"],
        ["sdk", "bibliotheque", "client", "paquet"],
        ["application", "app", "bureau", "cli"],
        ["limite", "debit", "quota", "429"],
        ["version", "notes", "historique"],
        ["point", "terminaison", "endpoint", "api", "chemin"],
        ["hors", "ligne", "sync"],
        ["raccourci", "clavier", "touche"],
        ["ia", "reponse", "demander", "assistant", "llm"],
        ["markdown", "md", "copier"],
    ],
}
