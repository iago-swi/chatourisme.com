# Chatourisme

Un site sur le chatourisme : choisir sa destination pour les chats qu'on va y voir, caresser et photographier. Première escale, Istanbul.

Le site existe en quatre langues, sous quatre noms : Chatourisme (français), Tourismeow (anglais), Tourismiau (allemand) et Turismiao (italien). Il est fait en HTML, CSS et JavaScript, sans outil de construction.

## Voir le site sur son ordinateur

```
python -m http.server 8140 --directory site
```

Puis ouvrir http://localhost:8140 dans un navigateur.

## Ajouter un article

```
python outils/saisie.py
```

Ou, sans ligne de commande, un double-clic sur `outils/lanceur.pyw`, qui laisse choisir entre publier pour de bon et faire un essai. Une page s'ouvre sur l'ordinateur. On y dépose des photos, on tape quelques notes, on vérifie l'endroit sur la carte. Claude rédige l'article en français, on le relit dans la page, puis « Publier » le traduit, fabrique les pages, l'enregistre sur GitHub et l'envoie sur le serveur. Avec `--essai`, tout se passe sur l'ordinateur et rien n'est publié.

Chaque article est une fiche dans `contenu/articles/`. Après une correction à la main dans une fiche, `python outils/fabriquer.py` refait les pages.

## Mettre le site en ligne

```
python outils/mettre-en-ligne.py
```

Sans option, le script fait un essai à blanc : il compare le dossier `site/` du dernier commit avec le serveur et liste les différences, sans rien envoyer. Avec `--envoyer`, il envoie les fichiers nouveaux ou modifiés, puis relit le serveur pour contrôler. `--methode ftp` fait la même chose par FTP, en secours. Les accès sont dans `outils/acces.local.toml`, qui reste sur l'ordinateur (modèle : `outils/acces.exemple.toml`).

## Publier un article sur Facebook et Instagram

```
python outils/paquet.py
```

Le script fabrique un « paquet à coller » pour le dernier article, ou pour celui dont on donne un bout du nom : les photos au format des réseaux, une image pour la story et les légendes en français puis en anglais. Il ne publie rien : on colle le paquet à la main dans Meta Business Suite. Le mode d'emploi est dans [social-media/LISEZ-MOI.md](social-media/LISEZ-MOI.md).

## Ce que contient ce dépôt

- `site/` : le site, tel qu'il est mis en ligne.
- `contenu/` : une fiche par article, d'où sont fabriquées les pages des articles.
- `outils/` : les scripts du projet : saisie d'un article, fabrication des pages, mise en ligne, paquets pour les réseaux.
- `social-media/` : la page Facebook et le compte Instagram : textes, images, réglages et mode d'emploi. Les paquets fabriqués n'y sont pas enregistrés.
- `archive/` : les anciennes versions (jusqu'à la 1.0) et les pistes abandonnées. Les versions suivantes se retrouvent par leur étiquette.
- `assets/` : la matière première, privée et absente de ce dépôt. `assets/input/` contient ce que l'auteur fournit (photos originales, traces GPS, lieux), `assets/generated/` les originaux des images et vidéos générées.

Le détail du rangement est dans [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md), l'historique dans [CHANGELOG.md](CHANGELOG.md), les règles de numérotation et de publication dans [VERSIONING.md](VERSIONING.md).

## Droits

Les textes et les photos de chats sont de Philippe Noth. Les illustrations ont été produites avec une IA. Tous droits réservés.
