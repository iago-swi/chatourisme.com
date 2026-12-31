# Chatourisme sur Facebook et Instagram : mode d'emploi

Ce dossier ne va pas sur le serveur. Il contient ce qu'il faut pour tenir la page Facebook et le compte Instagram, tous deux bilingues (français, puis anglais).

| Ici | Ce que c'est |
|---|---|
| `facebook/` | Les textes de la page (`textes.md`) et ses images : profil, couverture, post de présentation |
| `instagram/` | Les textes du compte (`textes.md`) et ses images : profil, post de présentation |
| `paquets/` | Les paquets à coller, un dossier par article. Fabriqués par `outils/paquet.py`, jamais enregistrés sur GitHub |
| `mots-diese.toml` | Les mots-dièse, par ville et par pays |
| `cadrages.toml` | Où couper une photo quand le recadrage automatique coupe le chat |
| `polices/` | Les deux polices du site, pour écrire sur les images |
| `CONCEPTION.md` | Le projet : pourquoi, quoi, et ce qui a été écarté |

## Publier un article sur les deux réseaux

### 1. Fabriquer le paquet

Dans le dossier du projet :

```
python outils/paquet.py                 le dernier article
python outils/paquet.py velvet          un article, retrouvé par un bout de son nom
python outils/paquet.py --tous          tous les articles
```

Le programme indique le dossier du paquet et son état : « prêt à coller », ou « PAS EN LIGNE, ne pas publier ».

```
paquets/2025-12-19-1400-balat-velvet-cafe/
  photo-1.jpg, photo-2.jpg     les photos, pour les deux réseaux
  story.jpg                    l'image verticale pour la story
  legende-instagram.txt        le texte pour Instagram
  legende-facebook.txt         le texte pour Facebook, avec l'adresse de l'article
```

### 2. Coller le paquet dans Meta Business Suite

Sur https://business.facebook.com, l'outil gratuit de Meta. Les intitulés sont ceux de l'écran en anglais, relevés le 31 décembre 2026 lors du premier post.

1. En haut à gauche, vérifier que le menu déroulant affiche **Chatourisme · Tourismeow**. Business Suite s'ouvre parfois sur une autre de vos pages : la choisir sous « Business portfolios ». Ne pas confondre avec l'ancienne page « Chatourisme » rangée sous « Other assets ».
2. **Create post**.
3. Sous **Post to**, vérifier que la page Facebook et le compte Instagram sont cochés tous les deux.
4. **Add photo/video**, puis choisir les photos dans l'ordre : `photo-1.jpg`, `photo-2.jpg`…
5. Sous « Post details », activer **Customize post for Facebook and Instagram**. Coller `legende-facebook.txt` du côté Facebook et `legende-instagram.txt` du côté Instagram.
6. Lieu (l'épingle sous le texte) : la ville, ou rien. Jamais un point précis.
7. Laisser **Boost** désactivé : c'est de la publicité payante.
8. Contrôler l'aperçu à droite, en passant de « Facebook Feed preview » à l'aperçu Instagram.
9. **Publish**, ou activer **Set date and time** sous « Schedule » pour choisir le jour et l'heure.

### 3. La story

Dans Business Suite, **Create story**, y glisser `story.jpg`, puis **Share story**, ou **Schedule**. Pour y ajouter un lien cliquable vers l'article, il faut la publier depuis le téléphone, avec l'autocollant **Link** d'Instagram.

## Trois règles que le programme ne peut pas tenir à votre place

1. **Un post seulement pour un article définitif.** Un post publié ne se refabrique pas : si l'article disparaît ensuite, le lien du post Facebook mène à une page introuvable.
2. **Jamais le post avant l'article.** Le programme le signale (« PAS EN LIGNE »), mais c'est vous qui publiez.
3. **Jamais plus précis que l'article.** Pas de géolocalisation sur un point, pas de position en temps réel, rien près du logement.

## Quand quelque chose ne va pas

- **Le chat est coupé sur une photo.** Ajouter une ligne dans `cadrages.toml` (le fichier explique comment), puis relancer le programme.
- **Le texte est à corriger.** Corriger l'article, pas le paquet, puis relancer le programme. Un paquet ne se retouche jamais à la main : il serait écrasé la fois suivante.
- **« REFUSÉ » : la légende est trop longue.** Instagram accepte 2200 caractères pour les deux langues ensemble. Le remède est de raccourcir l'article.
- **Les mots-dièse ne conviennent pas.** Les changer dans `mots-diese.toml`. Un post en porte cinq au plus.

## Pour qui modifie les programmes

- `python outils/test_paquet.py` vérifie les promesses du paquet (dimensions, légendes, mots-dièse, absence de données dans les images).
- `python outils/visuels_comptes.py` refait les images des deux comptes à partir de l'affiche du site.
- `outils/paquet.py` lit `contenu/articles/` et `site/images/` sans rien y écrire.
