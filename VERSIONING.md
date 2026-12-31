# Versions et publication

Ce document dit quand le site change de numéro de version, et comment une modification arrive en ligne.

## Ce qui reçoit un numéro, et ce qui n'en reçoit pas

| Modification | Numéro de version | Branche |
| --- | --- | --- |
| Le site lui-même : mise en page, navigation, nouvelle rubrique, nouvelle page écrite à la main, correction visible | Oui | `release/chatourisme-vX.Y.Z` |
| Un article ajouté, corrigé ou retiré | Non | `article/<identifiant>` |
| Les outils (`outils/`), la documentation, les réglages du dépôt | Non | `docs/<nom-court>` |

Un article est du contenu, pas une version du site : en voyage, il peut y en avoir plusieurs par semaine. Il ne touche ni au journal des versions, ni aux étiquettes, ni aux versions publiées sur GitHub. L'outil de saisie (`outils/saisie.py`) s'occupe de sa branche, de sa demande de fusion et de sa mise en ligne.

## Le numéro

Le numéro est `X.Y.Z` :

- `Z` augmente pour une correction ou une retouche, sans rien de nouveau.
- `Y` augmente quand le visiteur trouve quelque chose de nouveau : une rubrique, une page, une fonction. `Z` revient à 0.
- `X` augmente pour une refonte, ou quand des adresses du site changent. `Y` et `Z` reviennent à 0.

Le numéro est écrit à trois endroits, qui doivent dire la même chose :

- la première ligne de `site/css/style.css` (`/* Chatourisme X.Y.Z … */`), où `outils/fabriquer.py` le lit pour les pages des articles ;
- les `?v=X.Y.Z` derrière les feuilles de style et les scripts des pages écrites à la main, pour que les navigateurs rechargent ces fichiers ;
- le pied des quatre pages d'accueil (« chatourisme.com vX.Y.Z »).

Après un changement de numéro, `python outils/fabriquer.py` refait les pages des articles.

## Publier une version

Rien n'est poussé directement sur `main`, et `main` n'est jamais réécrite.

1. Partir de `main` à jour et créer la branche `release/chatourisme-vX.Y.Z`.
2. Faire la modification, changer le numéro aux trois endroits, ajouter la section de la version en haut de `CHANGELOG.md`, écrite pour les visiteurs.
3. Enregistrer, pousser la branche, ouvrir une demande de fusion dont le texte est la section du journal.
4. Fusionner avec un commit de fusion (ni « squash », ni « rebase ») et supprimer la branche.
5. Poser l'étiquette `vX.Y.Z` sur le commit de fusion et publier la version « Chatourisme X.Y.Z » sur GitHub, avec la même section comme notes. Une étiquette poussée n'est jamais déplacée ni supprimée : une erreur se corrige par une nouvelle version.
6. Mettre en ligne depuis `main` : `python outils/mettre-en-ligne.py` pour voir ce qui partirait, puis `--envoyer`.

Une modification sans numéro suit les étapes 1, 3 et 4, sans journal, sans étiquette et sans version publiée. Si elle change `site/`, elle se termine aussi par la mise en ligne.
