# Site personnel de Pascal Delfosse — version hors-ligne

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 200_Texte_personnaliser_Gif »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/200_Texte_personnaliser_Gif/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · code : 1 · sous-dossiers (non versionnés) : 2 |
| `image/` | HTML : 4 · images : 200 |
| `musique/` | HTML : 1 · audio : 7 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Site statique généré automatiquement à partir du contenu du dossier de travail. Aucun serveur requis : ouvrez `index.html` dans votre navigateur préféré.

## Ouverture locale

Double-cliquez sur **`index.html`** à la racine. Le site s'ouvre dans votre navigateur via le protocole `file://`. Aucune connexion Internet n'est requise.

Compatibilité testée : Chrome, Firefox, Edge (versions des deux dernières années).

## Structure du site

```
/
├── index.html                 ← accueil (hub des collections)
├── README.md                  ← ce fichier
├── image/
│   ├── index.html             ← galerie page 1 (50 GIFs)
│   ├── page-2.html            ← galerie page 2 (50 GIFs)
│   ├── page-3.html            ← galerie page 3 (50 GIFs)
│   ├── page-4.html            ← galerie page 4 (50 GIFs)
│   └── *.gif                  ← 200 fichiers
└── musique/
    ├── index.html             ← lecteur audio
    └── *.mp3                  ← 7 fichiers
```

## Récapitulatif chiffré

- **Collections** : 2 (image, musique)
- **Pages HTML produites** : 6
- **Médias indexés** : 207 (200 images + 7 pistes audio)
- **Pagination** : 4 pages de 50 GIFs pour le dossier `image/`

## Fonctionnalités

### Trois menus (centrés horizontalement sur chaque page)

1. **Menu principal** (`nav.main-menu`) — 11 liens vers les sections du site Pascal Delfosse en ligne.
2. **Menu social** (`nav.social-menu`) — Pinterest, Flickr, Tumblr, X, YouTube.
3. **Barre d'outils** (`header.toolbar`) — quatre boutons :
   - **Musique** : ouvre `/musique/index.html` en fenêtre séparée (480×380), persistance audio entre les pages.
   - **Police** : cycle 5 polices, choix mémorisé dans `localStorage["font-idx"]`.
   - **Accueil** : retour à `/index.html` racine.
   - **Mode sombre/clair** : bascule du thème, mémorisé dans `localStorage["theme"]`.

### Lightbox image

Sur les galeries d'images, un clic sur une vignette ouvre l'aperçu plein écran. Navigation :
- **Échap** : ferme la lightbox.
- **Flèche gauche / droite** : image précédente / suivante.
- Clic sur le fond noir ou sur **×** : fermeture.

### Persistance

- **Thème** (`light` / `dark`) — clé `localStorage["theme"]`.
- **Police courante** — clé `localStorage["font-idx"]` (index 0 à 4).

Les accès `localStorage` sont protégés par `try/catch` — si le navigateur bloque le stockage en mode `file://`, le site continue de fonctionner sans persistance.

## Charte visuelle

- **Couleurs** : rose poudré, vert sauge, blanc, or léger.
- **Variation par page** : chaque page utilise une forme de tuile (rond, hexagone, losange, trapèze, rectangle, carré), un gradient d'en-tête et un motif d'arrière-plan différents.
- **Animations** : transitions courtes (≤ 300 ms). Seule exception : le gradient animé du bouton Musique.

## Ressources externes (filedn.eu)

Les pages chargent à titre décoratif quelques ressources distantes :
- `style.css`, `basedusite.css` — feuilles de style supplémentaires
- `script.js` — enrichissement du menu social (icônes SVG, effet ripple)
- favicons (PNG + ICO)
- balise `canonical`

**Échec silencieux** : chaque balise `<link>` / `<script>` distante porte l'attribut `onerror="this.remove()"`. Si la connexion échoue, la balise est retirée et la page continue de fonctionner. **Tout le CSS et JS nécessaire à l'interface est inliné dans chaque page HTML** — aucune dépendance à un serveur distant.

Le script `menu.js` distant a été délibérément exclu : il exécutait `header.innerHTML = menuContent + header.innerHTML`, ce qui détruisait les boutons de la barre d'outils. Le menu équivalent est reproduit en HTML inline.

## Centrage des menus (triple verrouillage)

Le centrage des trois menus repose sur trois mécanismes superposés :
1. Couche CSS inline (`<style>`) avec règles `!important` et sélecteurs `body > nav.X`.
2. Attributs `style=""` sur les éléments eux-mêmes (battent toute CSS sans `!important`).
3. Script JS au `DOMContentLoaded` qui réapplique le centrage via `style.setProperty(..., 'important')`.

## Notes techniques

- Encodage : UTF-8 sans BOM.
- Liens internes : chemins relatifs uniquement. Espaces dans noms de fichiers encodés via `urllib.parse.quote`.
- JS : un seul gestionnaire `click` délégué sur `document`. Pas de `MutationObserver` non borné, pas de `cssText +=`, pas de polling.
- Idempotence : régénérer le site sur la même arborescence produit un résultat byte-identique.

## Régénération

Le script générateur (`_gen.py`) est supprimé après la livraison finale. Pour régénérer, déposez les médias dans des sous-dossiers et relancez le script source si vous le conservez ailleurs.
