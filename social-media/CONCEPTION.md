# Chatourisme sur Facebook et Instagram : le projet

État : approuvé par l'auteur le 30 décembre 2026 et construit le même jour. Les deux comptes ont été ouverts le 31 décembre 2026 (`@chatourisme` sur Instagram, `facebook.com/chatourisme`). Reste à faire, par l'auteur : juger les paquets d'essai. Le mode d'emploi est dans `LISEZ-MOI.md`.

## 1. Pourquoi

Chatourisme est une façon de voyager pour ceux qui aiment côtoyer des chats. En 2027, un voyage en Grèce et en Turquie alimentera le site en articles. Une page Facebook et un compte Instagram doivent réunir, avant et pendant ce voyage, des voyageurs qui aiment les chats, et les amener au site. Le site reste la maison : c'est le seul endroit qui appartient à son auteur.

Deux langues sont indispensables : le français d'abord, l'anglais ensuite. Le mot existe dans les deux langues, « Chatourisme » et « Tourismeow », et les deux doivent se voir.

## 2. Ce qu'on veut, ce qu'on ne veut pas

**On veut**

1. Les textes et les images pour ouvrir les deux comptes, prêts à copier.
2. Un programme qui fabrique, pour n'importe quel article du site, un « paquet à coller » : les images aux bonnes dimensions et les légendes dans les deux langues.
3. Trois paquets d'essai, pour juger du rendu avant d'aller plus loin.
4. Un mode d'emploi court pour publier un paquet.

**On ne veut pas, dans ce chantier**

- De publication automatique sur Facebook ou Instagram. La publication se fait à la main, au début comme ensuite : c'est un choix, pas une étape provisoire.
- Programmer les 48 articles actuels. Ils sont provisoires : les photos seront triées et retouchées, les textes précisés, et tout peut repartir de zéro.
- Créer les comptes : c'est l'auteur qui le fait.
- Toucher à `site/`, à `outils/saisie.py` ou à `outils/fabriquer.py`, en chantier pour la version 2.0.0.
- Une lettre d'information, la carte My Maps, de la publicité payante.

**Ce qui serait un échec, même si tout fonctionne**

- Un post qui renvoie à un article effacé depuis.
- Un post plus précis sur le lieu que l'article lui-même, ou une position en temps réel. Le post ne dit jamais rien que l'article ne dise déjà : un café nommé dans le titre de l'article (« Velvet Cafe ») peut l'être dans le post, mais le post n'est jamais géolocalisé sur un point, seulement sur la ville.
- Un visage reconnaissable, ou une image créée par une IA présentée comme une photo.
- Un compte qui ne parle qu'une langue, ou qui ne montre qu'un des deux mots.
- Un paquet qu'il faut retoucher à la main avant de le coller.

## 3. Contraintes

- Le dépôt GitHub est public. Tout ce qui est écrit ici et dans `social-media/` peut être lu par n'importe qui.
- Les règles de `PROJECT_STRUCTURE.md` : un sous-dossier par réseau dans `social-media/`, aucun chemin qui sort du dossier, rien de ce dossier sur le serveur.
- Les images viennent de `site/images/`, qui ne contient que des copies sans données de prise de vue ni position. Jamais de `assets/`.
- Les photos du site font 1205 × 1600 (verticales) ou 1600 × 1205 environ. Sur 85 photos, 72 sont verticales.
- Les polices du site (Yeseva One, Alegreya Sans) ne sont pas dans le projet : le site les charge chez Google Fonts.
- Sur Instagram, un lien dans une légende n'est pas cliquable. Le seul lien est celui de la bio.

## 4. Les façons de faire envisagées

| | Paquet à coller | Bouton unique | Les deux |
|---|---|---|---|
| Principe | Le programme prépare, l'auteur publie dans Meta Business Suite | L'outil de saisie publie aussi sur Facebook et Instagram | Le paquet d'abord, le bouton ensuite |
| Effort par article | Une à deux minutes | Aucun | Une à deux minutes, puis aucun |
| Mise en place | Aucune | Un compte développeur Meta et une clé d'accès | La même, plus tard |
| Risque | Faible | Les règles de Meta changent ; la story n'a pas de lien | Faible |

**Choix de l'auteur : le paquet à coller, pour de bon.** Le programme automatique ne s'occupe que du site, où un article est lié à d'autres pages (listes, accueil, articles voisins) et où l'envoi des fichiers doit être géré. Sur Facebook et Instagram, un post ne dépend de rien d'autre : le coller à la main suffit et ne peut pas tomber en panne.

Écartés d'emblée : un service tiers de programmation (abonnement, intermédiaire de plus), un compte par langue (travail doublé, public coupé en deux), le pilotage du navigateur par Claude à chaque post (fragile).

## 5. Les deux comptes

### Nom et langues

| | Proposition | Si c'est refusé ou déjà pris |
|---|---|---|
| Nom affiché (les deux réseaux) | `Chatourisme · Tourismeow` | `Chatourisme – Tourismeow`, puis `Chatourisme / Tourismeow` |
| Identifiant (les deux réseaux) | `chatourisme` | à décider ensemble : il doit être le même sur les deux réseaux |
| Second identifiant à réserver, facultatif | `tourismeow` | rien : c'est une simple précaution |

Un seul compte par réseau, bilingue. Le nom affiché porte les deux mots ; l'identifiant, qui ne peut en porter qu'un, reprend l'adresse du site. Chaque texte est écrit en français puis en anglais, séparés par un tiret long sur sa propre ligne, comme sur la page Facebook de ValaisIT.

### Ce qui est livré

- `facebook/textes.md` : réglages de la page (nom, identifiant, catégorie, site web, bouton), bio, post de présentation à épingler, ordre des opérations pour créer la page.
- `instagram/textes.md` : réglages (compte professionnel, catégorie, lien), bio de 150 caractères au plus, post de présentation, liaison avec la page Facebook.
- `facebook/images/profil.png` et `instagram/images/profil.png` : la tête de chat rousse sur fond bleu nuit du site (`site/images/favicon.svg`), en 1080 × 1080, lisible dans un rond.
- `facebook/images/couverture.jpg` : l'affiche du site (le chat roux sur le quai, face au couchant), en 1640 × 624, le chat et la mosquée entre 305 et 1390 pixels pour survivre au recadrage sur téléphone.

- `facebook/images/post-presentation.jpg` et `instagram/images/post-presentation.jpg` : l'image du post de présentation, en 1080 × 1350. C'est l'affiche du site dans son format vertical, avec les deux mots. *(Choix de Claude : ce post ne dépend ainsi d'aucune des photos provisoires.)*

L'affiche et la tête de chat sont des illustrations, déjà utilisées comme telles sur le site : personne ne peut les prendre pour des photos. La règle « pas d'image créée par une IA présentée comme une photo » ne les concerne pas ; elle interdit de fabriquer des photos de chats.

L'angle des textes est celui du site : il manquait un mot (œnotourisme, cyclotourisme… chatourisme). Les lieux cités sont ceux déjà visités, Istanbul et Kotor ; la Grèce et le reste de la Turquie sont annoncés pour 2027 sans rien promettre de précis. L'adresse des comptes est `social@chatourisme.com`, créée par l'auteur pour les réseaux.

## 6. Le paquet à coller

### Ce que l'auteur fait

```
python outils/paquet.py balat-velvet        un article, retrouvé par un bout de son nom
python outils/paquet.py                     le dernier article
python outils/paquet.py --tous              tous les articles
```

Le programme écrit un dossier et donne son chemin :

```
social-media/paquets/2025-12-19-1400-balat-velvet-cafe/
  photo-1.jpg              1080 × 1350, pour Instagram et Facebook
  photo-2.jpg
  story.jpg                1080 × 1920
  legende-instagram.txt
  legende-facebook.txt
```

Dans Meta Business Suite, l'auteur crée une publication pour les deux réseaux, y glisse les photos et colle la légende de chaque réseau. La story se publie de la même façon, ou depuis le téléphone si l'on veut y ajouter un lien cliquable.

### Les photos

- Toutes les photos de l'article, dans l'ordre de l'article, dix au plus.
- Toutes au format vertical 4:5 (1080 × 1350), celui qui occupe le plus de place à l'écran. Une photo verticale perd une fine bande en haut et en bas ; une photo horizontale est recadrée autour de son centre.
- Quand ce recadrage coupe le chat, une ligne dans `social-media/cadrages.toml` déplace le centre pour cette photo. Par défaut, le fichier est vide.
- Aucun texte ni logo sur les photos : sur un compte de photographie, l'image nue fait mieux.
- JPEG, sans aucune donnée de prise de vue.

### La story

Une image verticale 1080 × 1920 sur fond bleu nuit (`#1B2440`) : la première photo de l'article dans un cadre, le titre en français en Yeseva One, le titre anglais en dessous en plus petit s'il est différent, une ligne « quartier, ville · mois et année », et en bas la tête de chat avec « Chatourisme · Tourismeow » et « chatourisme.com ».

### Les légendes

```
Velvet Cafe · Balat, Istanbul · décembre 2025

La meilleure place est prise. Le chat tigré a empilé les coussins, ou quelqu’un l’a fait pour lui, et il n’a aucune intention de partager.

Je m’installe à côté avec un thé. Vingt minutes plus tard, un seul de nous deux a bougé.

—

Velvet Cafe · Balat, Istanbul · December 2025

The best seat is taken. The tabby has stacked up the cushions, or someone did it for him, and he has no intention of sharing.

I sit down next to him with a tea. Twenty minutes later, only one of us has moved.

[ligne de lien, différente selon le réseau]

#chatourisme #tourismeow #istanbul #catsofistanbul
```

- Le titre, le lieu et le texte viennent tels quels de la fiche de l'article, dans les deux langues. Rien n'est réécrit.
- Le mois et l'année de la photo figurent toujours : un post publié en 2027 peut montrer un chat de 2023, et il faut que cela se voie.
- Ligne de lien sur Instagram : `chatourisme.com · lien dans la bio / link in bio`.
- Ligne de lien sur Facebook : l'adresse de l'article en français, puis celle de l'article en anglais.
- Mots-dièse : cinq au plus. Toujours `#chatourisme` et `#tourismeow`, puis ceux du lieu. La liste par ville et par pays est dans `social-media/mots-diese.toml`, que l'auteur peut modifier.
- Les légendes des photos et les textes alternatifs de l'article ne sont pas repris.

### Garde-fous *(choix de Claude)*

- **Article absent du site.** Avant d'écrire le paquet, le programme demande au site si les pages française et anglaise de l'article sont en ligne. Si ce n'est pas le cas, il fabrique quand même le paquet, l'affiche en clair (« PAS EN LIGNE, ne pas publier ») et dépose un fichier d'avertissement dans le dossier. Les paquets d'essai servent à juger du rendu, pas à être publiés : leurs articles sont en ligne, mais provisoires.
- **Article effacé après coup.** Aucun programme ne peut l'empêcher. La règle est donc humaine et figure dans le mode d'emploi : on ne publie un post que pour un article définitif, et l'adresse d'un article ne change plus jamais une fois créée (règle déjà en vigueur sur le site).
- **Position en temps réel.** Le paquet n'ajoute aucun délai : il suit l'article. Le moment où un article peut paraître se décide dans l'outil du site, pas ici. Le mode d'emploi rappelle de ne pas publier le post avant l'article.
- **Légende trop longue.** Un article fait deux ou trois phrases, et les deux langues ensemble environ 700 caractères, pour 2200 permis par Instagram. Si une légende dépasse, le programme s'arrête pour cet article et le dit : le remède est de raccourcir l'article, pas de couper le post.

### D'où viennent les données

`outils/paquet.py` lit les fiches de `contenu/articles/` avec les fonctions de `outils/fabriquer.py` (`charger`, `lieu_complet`, les noms de mois, l'adresse de chaque page), sans rien y modifier. Si une fiche change ou disparaît, on relance le programme : un paquet n'est jamais corrigé à la main.

`social-media/paquets/` n'est pas enregistré sur GitHub : tout s'y refabrique. Le reste de `social-media/` l'est.

## 7. Ordre du travail

1. Textes et images des deux comptes. L'auteur peut alors créer la page et le compte pour réserver le nom, même vides.
2. Le programme des paquets, puis trois paquets d'essai tirés d'articles actuels : un article à une photo verticale, un à plusieurs photos, un qui commence par une photo horizontale. Ils sont jetables.
3. L'auteur juge le rendu sur les images. On corrige.
4. Le mode d'emploi (`social-media/LISEZ-MOI.md`), vérifié à l'écran lors du premier vrai post.

Plus tard, hors de ce chantier : publier pour de bon quand la sélection de photos est arrêtée ; faire fabriquer le paquet par l'outil de saisie au moment où un article est publié.

## 8. Enregistrement sur GitHub

Selon `VERSIONING.md`, les outils et la documentation ne reçoivent pas de numéro de version : ces fichiers sont partis par la branche `docs/reseaux-sociaux` et une demande de fusion, le 31 décembre 2026, après la version 2.1.0 qui a ajouté au site les liens vers les deux comptes. `social-media/paquets/` n'est pas enregistré : tout s'y refabrique.

## 9. Laissé au constructeur

- La mise en page exacte de la story et de la couverture, dans les couleurs et les polices du site.
- La recomposition de la couverture si le chat de l'affiche tombe hors de la zone sûre (un chat détouré existe dans `assets/generated/images/`).
- La façon de retrouver un article par un bout de son nom, et les messages du programme.
- Le contenu initial de `mots-diese.toml`.
- Les contrôles : dimensions exactes, absence de données dans les JPEG, légende de 2200 caractères au plus, cinq mots-dièse au plus.

## 10. À confirmer par l'auteur

- **Les deux polices.** Accord donné le 30 décembre 2026 : Yeseva One et Alegreya Sans (licence libre SIL, texte joint) sont dans `social-media/polices/`.
