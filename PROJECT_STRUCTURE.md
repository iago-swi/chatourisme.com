# Organisation des fichiers d'un projet de site web

Ce document décrit le rangement de ce projet. Il s'applique tel quel à tout autre projet de site en HTML, CSS et JavaScript sans étape de construction.

## L'arborescence

```
nom-du-projet/
├── site/                  Le site. Ce dossier, et lui seul, va sur le serveur.
├── assets/                La matière première. Ne va jamais sur le serveur.
│   ├── input/             Ce que je fournis. On le lit, on n'y écrit jamais.
│   │   ├── photos/        Photos d'appareil photo ou de smartphone, un dossier par voyage ou par sujet
│   │   ├── GPS tracks/    Traces GPS (.gpx, .kml)
│   │   ├── POIs/          Lieux exportés de Google My Maps (.kmz, .kml)
│   │   ├── data/          Fichiers CSV, tableaux
│   │   ├── images/        Images et illustrations que j'apporte (portrait, logo, captures d'écran, dessins)
│   │   └── documents/     Textes, briefs, documents de référence
│   └── generated/         Ce qui sort d'un outil (Higgsfield, Nano Banana…), en pleine définition
│       ├── images/
│       ├── videos/
│       └── SOURCES.md     Pour chaque fichier : outil, date, ce que c'est, où il sert
├── versions/              Une copie figée de site/ par version publiée : v1.0, v1.1… Inutile si le projet est sur GitHub.
├── design-system/         (projets de marque) Le système de design, avec ses images
├── social-media/          (projets de marque) Les visuels pour les réseaux, un dossier par réseau
│   ├── instagram/         Carrousels, stories
│   ├── facebook/
│   └── youtube/           Miniatures, bannières, descriptions
├── newsletter/            (projets de marque) Modèles d'e-mail
├── contenu/               (au besoin) Le contenu que des scripts transforment en pages : une fiche par article
├── outils/                (au besoin) Scripts du projet, par exemple la mise en ligne
├── skills/                (au besoin) Skills Claude rangés avec le projet, non installés
├── archive/               Ce qui ne sert plus : pistes abandonnées, maquettes, anciens paquets d'envoi
├── CHANGELOG.md           Journal des versions, la plus récente en haut
├── PROJECT_STRUCTURE.md   Ce document
├── .claude/               Réglages de Claude Code pour le projet (aperçu local)
└── .github/               (si le projet est sur GitHub) Automatismes, par exemple la mise en ligne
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

### `assets/` : la matière première

- Deux sous-dossiers, selon **qui a fait le fichier** : `input/` pour ce que je fournis, `generated/` pour ce qui sort d'un outil. Un fichier généré va dans `generated/` même si c'est moi qui ai lancé l'outil.
- Rien d'`assets/` ne va sur le serveur, ni sur GitHub : seule la notice `assets/LISEZ-MOI.txt` est publiée.

`assets/input/` : ce que je fournis

- C'est un dépôt. Les fichiers y restent tels que je les ai donnés : on ne les modifie pas, on ne les renomme pas et on n'y ajoute rien d'autre.
- Un sous-dossier par type de source. Si un nouveau type arrive (vidéos, polices), il reçoit son propre sous-dossier.
- Les originaux peuvent contenir des données personnelles (coordonnées GPS des photos, traces qui partent du domicile). Les images du site sont des copies réduites et nettoyées, enregistrées dans `site/images/`.

`assets/generated/` : ce qui sort d'un outil

- On y garde les originaux en pleine définition des images et des vidéos générées. Sans cela, ils n'existent que dans le compte de l'outil ou dans un dossier temporaire.
- `SOURCES.md` dit pour chaque fichier avec quel outil il a été fait, quand, ce qu'il représente et où il sert dans le site.
- Les fichiers de travail intermédiaires (essais, découpes, masques en cours) n'y vont pas.

### `versions/` : les versions publiées

- À chaque version visible par les visiteurs : une entrée dans `CHANGELOG.md`, puis une copie de `site/` dans `versions/vX.Y`.
- Une copie figée ne se modifie plus. Pour revenir en arrière, on la recopie dans `site/`.
- Numérotation : MAJEUR.MINEUR.CORRECTIF. Le dossier porte le numéro sans le dernier chiffre quand il vaut zéro (`v1.1` pour 1.1.0).
- Si le projet est sur GitHub, les étiquettes (tags) et les publications jouent ce rôle : on ne crée pas de dossier `versions/`. Une version antérieure au dépôt se range dans `archive/versions/`.

### Les autres livrables d'un projet de marque

- Quand le projet ne produit pas seulement un site (système de design, visuels pour les réseaux, e-mails), chaque livrable a son propre dossier à la racine : `design-system/`, `social-media/`, `newsletter/`.
- `social-media/` regroupe tous les réseaux, un sous-dossier par réseau (`instagram/`, `facebook/`, `youtube/`…). Il n'y a donc jamais de dossier `instagram/` ou `facebook/` à la racine. La newsletter reste à part : c'est de l'e-mail, pas un réseau.
- Chacun fonctionne seul, comme `site/` : il contient ses pages et une copie réduite des images qu'il utilise (`images/`, ou `img/` pour un e-mail). Aucun chemin ne sort du dossier, sauf les liens du système de design vers les originaux dans `assets/` (`input/images/` ou `generated/images/`).
- Ces dossiers ne vont pas sur le serveur du site.
- Les images générées (par exemple avec Nano Banana) sont des sources : leurs originaux vont dans `assets/generated/images/`. Les documents de référence que je fournis vont dans `assets/input/documents/`.
- `contenu/` contient le texte et les réglages des pages qu'un script fabrique (par exemple une fiche par article de blog). Les pages fabriquées vont dans `site/` ; on corrige la fiche, pas la page. Les brouillons de l'outil de saisie y restent sur l'ordinateur.
- `outils/` contient les scripts qui servent le projet (mise en ligne, contrôles). Ils ne vont pas sur le serveur. Un fichier d'accès y porte l'extension `.local.toml` et n'est jamais publié.
- `skills/` contient des skills Claude gardés avec le projet. Ils ne sont pas installés : pour en utiliser un, copier son dossier dans le dossier des skills de Claude.
- Les outils peuvent créer un dossier de réglages à la racine, comme `.claude/` (par exemple `.impeccable/`). Il y reste.

### `archive/` : ce qui ne sert plus

- Tout ce qu'on garde pour mémoire sans en avoir besoin. Le projet doit fonctionner si on supprime ce dossier.
- Un fichier `LISEZ-MOI.txt` y explique ce que contient chaque sous-dossier.

### La racine du projet

- Elle ne contient que les dossiers ci-dessus (ceux des projets de marque seulement s'ils servent) et les deux documents. Aucun fichier de travail n'y traîne.
- Les fichiers temporaires (essais, captures de contrôle, scripts jetables) vivent hors du projet ou sont supprimés à la fin de la tâche.

## Pour démarrer un nouveau projet

1. Créer `site/`, `assets/input/` avec ses sous-dossiers utiles, et `assets/generated/`.
2. Copier ce document et créer un `CHANGELOG.md` vide.
3. Déposer les sources dans `assets/input/`, puis construire le site dans `site/`. Chaque original généré en route est enregistré dans `assets/generated/` et noté dans `SOURCES.md`.
4. À la première mise en ligne : version 1.0, entrée dans le journal, copie dans `versions/v1.0` (ou étiquette `v1.0.0` sur GitHub).
