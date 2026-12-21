# Organisation des fichiers d'un projet de site web

Ce document décrit le rangement de ce projet. Il s'applique tel quel à tout autre projet de site en HTML, CSS et JavaScript sans étape de construction.

## L'arborescence

```
nom-du-projet/
├── site/                  Le site. Ce dossier, et lui seul, va sur le serveur.
├── assets/                Tout ce que je fournis. Ne va jamais sur le serveur.
│   ├── images/            Images et illustrations (portrait, logo, captures d'écran, dessins)
│   ├── photos/            Photos d'appareil photo ou de smartphone, un dossier par voyage ou par sujet
│   ├── POIs/              Lieux exportés de Google My Maps (.kmz, .kml)
│   └── GPS tracks/        Traces GPS (.gpx, .kml)
├── versions/              Une copie figée de site/ par version publiée : v1.0, v1.1…
├── archive/               Ce qui ne sert plus : pistes abandonnées, maquettes, anciens paquets d'envoi
├── CHANGELOG.md           Journal des versions, la plus récente en haut
├── PROJECT_STRUCTURE.md   Ce document
├── README.md              Présentation du projet, si le projet est sur GitHub
├── .gitignore             Ce qui ne doit pas être publié sur GitHub : assets/ et les fichiers de test
└── .claude/               Réglages de Claude Code pour le projet (aperçu local)
```

## Les règles

### `site/` : ce qui est en ligne

- C'est l'équivalent du dossier `dist` d'une application. Comme il n'y a pas d'étape de construction, on travaille directement dedans.
- Mettre en ligne, c'est copier **le contenu** de `site/` à la racine du domaine. Rien d'autre du projet ne doit être envoyé.
- Tous les liens internes sont relatifs, pour que le site fonctionne aussi dans un sous-dossier ou ouvert depuis le disque.
- Contenu habituel :

```
site/
├── index.html             Page d'entrée (ici, elle redirige vers la langue du visiteur)
├── 404.html               Page des adresses introuvables
├── .htaccess              Réglages du serveur (ici, la page 404)
├── fr/  en/  de/  it/     Un dossier par langue, avec les mêmes pages dans chacun
├── css/                   Feuilles de style
├── js/                    Scripts et données
└── images/                Images du site, déjà réduites et sans données personnelles
```

- Un site en une seule langue n'a pas de dossiers de langue : ses pages sont directement dans `site/`.

### `assets/` : ce que je fournis

- Ce dossier n'est jamais publié, ni sur le serveur ni sur GitHub.
- C'est un dépôt. Les fichiers y restent tels que je les ai donnés : on ne les modifie pas et on ne les renomme pas.
- Un sous-dossier par type de source. Si un nouveau type arrive (textes, vidéos, polices), il reçoit son propre sous-dossier.
- Les originaux peuvent contenir des données personnelles (coordonnées GPS des photos, traces qui partent du domicile). Les images du site sont des copies réduites et nettoyées, enregistrées dans `site/images/`.

### `versions/` : les versions publiées

- À chaque version visible par les visiteurs : une entrée dans `CHANGELOG.md`, puis une copie de `site/` dans `versions/vX.Y`.
- Une copie figée ne se modifie plus. Pour revenir en arrière, on la recopie dans `site/`.
- Numérotation : MAJEUR.MINEUR.CORRECTIF. Le dossier porte le numéro sans le dernier chiffre quand il vaut zéro (`v1.1` pour 1.1.0).
- Si le projet est sur GitHub, les étiquettes (tags) et les publications jouent ce rôle : le dossier `versions/` devient inutile.

### `archive/` : ce qui ne sert plus

- Tout ce qu'on garde pour mémoire sans en avoir besoin. Le projet doit fonctionner si on supprime ce dossier.
- Un fichier `LISEZ-MOI.txt` y explique ce que contient chaque sous-dossier.

### La racine du projet

- Elle ne contient que les dossiers et les documents ci-dessus. Aucun fichier de travail n'y traîne.
- Les fichiers temporaires (essais, captures de contrôle, scripts jetables) vivent hors du projet ou sont supprimés à la fin de la tâche.

## Pour démarrer un nouveau projet

1. Créer `site/` et `assets/` avec ses sous-dossiers utiles.
2. Copier ce document et créer un `CHANGELOG.md` vide.
3. Déposer les sources dans `assets/`, puis construire le site dans `site/`.
4. À la première mise en ligne : version 1.0, entrée dans le journal, copie dans `versions/v1.0`.
