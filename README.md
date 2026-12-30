# Chatourisme

Un site sur le chatourisme : choisir sa destination pour les chats qu'on va y voir, caresser et photographier. Première escale, Istanbul.

Le site existe en quatre langues, sous quatre noms : Chatourisme (français), Tourismeow (anglais), Tourismiau (allemand) et Turismiao (italien). Il est fait en HTML, CSS et JavaScript, sans outil de construction.

## Voir le site sur son ordinateur

```
python -m http.server 8140 --directory site
```

Puis ouvrir http://localhost:8140 dans un navigateur.

## Mettre le site en ligne

```
python outils/mettre-en-ligne.py
```

Sans option, le script fait un essai à blanc : il compare le dossier `site/` du dernier commit avec le serveur et liste les différences, sans rien envoyer. Avec `--envoyer`, il envoie les fichiers nouveaux ou modifiés, puis relit le serveur pour contrôler. `--methode ftp` fait la même chose par FTP, en secours. Les accès sont dans `outils/acces.local.toml`, qui reste sur l'ordinateur (modèle : `outils/acces.exemple.toml`).

## Ce que contient ce dépôt

- `site/` : le site, tel qu'il est mis en ligne.
- `outils/` : les scripts du projet, dont la mise en ligne.
- `archive/` : les anciennes versions (jusqu'à la 1.0) et les pistes abandonnées. Les versions suivantes se retrouvent par leur étiquette.
- `assets/` : la matière première, privée et absente de ce dépôt. `assets/input/` contient ce que l'auteur fournit (photos originales, traces GPS, lieux), `assets/generated/` les originaux des images et vidéos générées.

Le détail du rangement est dans [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md), l'historique dans [CHANGELOG.md](CHANGELOG.md).

## Droits

Les textes et les photos de chats sont de Philippe Noth. Les illustrations ont été produites avec une IA. Tous droits réservés.
