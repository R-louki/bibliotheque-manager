# La Bibliothèque du Manager — sources & passation

Ce fichier sert de mémoire du projet pour reprendre le travail dans une nouvelle session Claude (Claude Code ou claude.ai) sur un autre compte.

> **Reprise sur un autre compte ou un autre PC : lire d'abord `passation/README.md`**, puis `passation/ETAT.md` (où en est le projet, décisions en attente) et `passation/DECISIONS.md` (règles du propriétaire, choix techniques, pièges). `passation/PROMPT_DE_REPRISE.md` contient le premier message à coller dans la nouvelle session. La mémoire de l'ancien compte est copiée dans `passation/memoire-claude/`.
> Points qui complètent ce fichier (depuis le 14-15 novembre 2026) : le mode pages du Coran est immersif (plein écran, menu ☰) ; la police du Coran est **KFGQPC Qaloon servie telle quelle** (licence : pas de modification) et non plus Scheherazade ; le comptage des versets reste celui de Médine.

> **Lecteur PDF (novembre 2026)** : `openViewer(source, titre, {key})` dans `template.html` — pdf.js 3.11.174 **hébergé** dans `vendor/pdfjs/` du site (branche `main`, Apache-2.0, chargé à la demande), défilement continu ou pages à glissement horizontal (sens LTR/RTL), texte sélectionnable, recherche, table des matières, signets, thèmes jour/sépia/nuit, reprise à la dernière page. « Mes PDF » (feuille du compte) enregistre les PDF de l'utilisateur **uniquement sur son appareil** (IndexedDB, clés `doc:…`) : ne jamais publier de PDF de livre sur le site (dossier `Livres/` exclu de git via `.git/info/exclude`).

## Le projet en bref
- Site : https://r-louki.github.io/bibliotheque-manager/ (FR), `/en/`, `/ar/` (arabe, RTL).
- Dépôt GitHub : `R-louki/bibliotheque-manager`
  - branche `main` = **site généré** (servi par GitHub Pages, ne pas éditer à la main sauf `confidentialite.html`, `README.md`, `icons/`, `vendor/`, `manifest.webmanifest`).
  - branche `sources` = **ce dossier** : les sources et le générateur.
- 40 livres de management / compétences / sciences humaines : fiche complète, carte mentale (SVG), quiz, parcours, statistiques, notes, communauté.
- Comptes : Supabase (projet `tujlyauskqaqwgeppdnj`, clé publishable dans `build.py`) — e-mail + **Google** (OAuth client « bibliotheque-du-manager » sur Google Cloud, app en production ; le secret est stocké côté Supabase uniquement, **jamais dans le dépôt**).
- Contact / propriétaire : pro.loukil@gmail.com. Page confidentialité bilingue : `main/confidentialite.html`.

## Arborescence (branche `sources`)
- `books/<id>.txt` — fiche FR d'un livre. Format :
  - en-tête `clé: valeur` (id, t, o, a, y, cat, p, c, center, pitch)
  - `=== Branche` (8 branches), `--- Nœud`, `kw: a · b · c`, paragraphes, listes `- `, encadrés `> Label | texte` (labels : À retenir, Exercice, Question clé, Question de réflexion, Parcours conseillé).
- `quizzes.json` — quiz FR.
- `template.html` + `map.js`, `step1.js`, `step2.js`, `step3.js`, `pwa.py` — appli (une seule page).
- `i18n/<en|ar>/ui.json` — traductions de l'interface.
- `i18n/<lang>/books/<id>.json` — titres, mots-clés, quiz traduits (40/40 faits).
- `i18n/<lang>/full/<id>.txt` — **texte complet traduit** (même format que `books/` sans l'en-tête). Doit avoir exactement le même nombre de branches et de nœuds que la fiche FR, dans le même ordre. Les labels d'encadrés restent en français (`> À retenir |` …) : l'interface les traduit.

## Mise à jour d'interface (`ui.css`, `ui.js`)
- Chargés après le gabarit par `build.py` (et mis en cache par `pwa.py`) : onglets des sections en haut de l'accueil, grille de thèmes à la place du carrousel, boutons harmonisés, bouton « Commencer la lecture », animations (coupées si l'appareil demande moins de mouvement).
- Retirer les deux lignes de chargement dans `build.py` rend l'ancienne interface.

## Sections et accueil immersif
- Chaque fiche peut avoir `section: Business | Islamiques | Scientifiques | Histoire` (défaut : Business, voir `build.py`). `cat` reste la sous-catégorie ; `catId` (FR, ajouté par `build.py`) sert aux icônes.
- L'accueil est un « hall » plein écran (`#hall` dans `template.html`, bloc « Accueil immersif ») : une scène illustrée par section, glissement entre sections, carrousel de thèmes. Toucher un thème ou « Voir les N livres » ouvre la liste existante (mode `browse`, filtres `sec`/`cat`) ; « ← Sections » revient au hall.
- Les sections sans livre affichent des thèmes provisoires (`H_PH`) ; ils s'effacent dès qu'un livre y est ajouté. Textes et noms traduits via `i18n/*/ui.json`.
- Format libre : pas de nombre de branches ni de durée imposés (le temps de lecture vient du nombre de mots). Le futur champ `format: parcours` est prévu pour les textes longs.
- Section Islamiques : à cadrer avec le propriétaire (sources, école, ton) avant tout livre.
- **Coran (riwaya de Qalun)** : vue `#quran` du gabarit (liste des 114 sourates, lecture, toucher d'un verset = tafsir al-Muyassar ou as-Sa'di reproduit tel quel, reprise de lecture, police Scheherazade New). Données dans `quran/` : `qalun.json` (texte officiel du Complexe du Roi Fahd v10, 6 214 versets, avec page/ligne ; contrôles et 4 corrections décrits dedans), `map_to_hafs.json` (verset de Qalun → verset(s) de Hafs, identique à Quranpedia), `tafsir/*.json`. `quran/tools/` (scripts de vérification, chemins locaux) et le PDF de référence ne sont pas versionnés. Le build inclut le Coran par défaut ; `WITH_QURAN=0` le retire du site (le dossier `quran/` est alors supprimé du site : ne pas le publier ainsi par erreur).
- **Contrôles faits sur le texte** : 6 214 versets, mêmes effectifs par sourate que le mushaf imprimé de Médine (PDF fourni, pagination identique sur 601 pages sur 604), les données officielles et Quranpedia (aucune différence de lettre/signe avec Quranpedia). Les corrections 2:71, 33:37, 34:23, 58:10 viennent du mushaf imprimé (les données officielles y diffèrent). 53:61 : pas de signe de sajda, comme dans le mushaf imprimé. **Pas encore relu par un lecteur de Qalun** ; licences du Complexe (texte, police) non confirmées : retrait sur demande (pro.loukil@gmail.com). Une version locale sans compte est possible : sur `localhost`, l'écran de connexion est masqué.
- Pour tester en local sans compte : ouvrir la page puis masquer `#auth` dans la console.

## Construire et publier
```bash
git clone -b sources https://github.com/R-louki/bibliotheque-manager build
git clone -b main    https://github.com/R-louki/bibliotheque-manager bibliotheque-manager
cd build && python3 build.py          # écrit dans ../bibliotheque-manager (ou SITE_DIR=...)
# vérifier : aucune ligne « ! structure différente » ; ligne « N textes complets »
cd ../bibliotheque-manager && git add -A && git commit -m "..." && git push   # Pages se déploie seul
cd ../build && git add -A && git commit -m "..." && git push                  # sauvegarder les sources
```
Test local : `cd bibliotheque-manager && python3 -m http.server 8765`.

## État au 3 novembre 2026
Fait : étapes 1–3 (appli, apprentissage, communauté), étape 4 (EN/AR de l'interface, des métadonnées, cartes et quiz ; connexion Google en ligne).

**Terminé — traduction intégrale des fiches (demande : « la traduction en anglais, arabe concerne aussi les livres, tout »)**
- Faits (EN + AR) — 40/40 : womack-lean, liker, goldratt, ohno, rother-shook, rother-kata, drucker-eff, grove, scott, lencioni, collins, sinek, covey, goldsmith, kahneman, christensen, ocean, drucker-mgmt, zhuo, marquet, doerr, horowitz, mcchrystal, carnegie, patterson, voss, cialdini, newport, clear, dehaene, brown, young, ericsson, dweck, harari, frankl, lebon, taleb, csikszentmihalyi, morel.
- Reste à faire — 0.
- Méthode : lire `books/<id>.txt`, écrire `i18n/en/full/<id>.txt` puis `i18n/ar/full/<id>.txt`, lancer `build.py`, publier (un commit par livre : « Texte complet traduit (EN, AR) : <titre original> »).
- Conventions : en anglais, citer les autres livres par leur titre original anglais ; en arabe, titre traduit entre guillemets « » (et titre original en italique la première fois) ; noms propres translittérés de façon cohérente (دراكر، غروف، لنسيوني، كولينز، كانمان…).

## Points ouverts
- Vérifier avec l'utilisateur que la connexion Google fonctionne de bout en bout.
- Un ancien client OAuth inutile (883241528093-…) existe dans le projet Firebase « Fahim » : à supprimer si l'utilisateur le souhaite.
