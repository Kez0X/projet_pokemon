# Projet AD : qu'est-ce qui rend un Pokémon populaire ?

Projet en binôme (Luka Baudrant, Lucas Provost) du cours de DAD (M2). On a voulu appliquer les méthodes vues en cours et en TP (exploration, clustering, réseaux, transformations) à une question simple : **qu'est-ce qui fait qu'un Pokémon est aimé plutôt qu'un autre ?** La génération, le stade d'évolution, le fait d'être un starter ou un légendaire, le design, la couleur, le son du nom, la place parmi les Pokémon qui lui ressemblent, le pays, les événements (jeux, films, Pokémon GO)…

Le rendu final est un dashboard Dash, « Le Pokédex de Noël ».

> **Le plus simple pour voir le projet : le site est en ligne, rien à installer.**
> 👉 **https://projet-pokemon-gules.vercel.app/**
>
> Toutes les analyses y sont, une page par question, et la page **Méthodes** récapitule les méthodes du cours utilisées. Ce README sert à comprendre comment on a travaillé, pourquoi on a fait ces choix, et à tout relancer chez soi si besoin.

---

## Sommaire

1. [Ce qu'il y a dans le dépôt](#1-ce-quil-y-a-dans-le-dépôt)
2. [Les schémas Excalidraw](#2-les-schémas-excalidraw)
3. [Lancer le projet](#3-lancer-le-projet) (trois niveaux : le site, le dashboard en local, toute la chaîne)
4. [La méthodologie et nos choix, notebook par notebook](#4-la-méthodologie-et-nos-choix-notebook-par-notebook)
5. [Les principes qu'on a suivis partout](#5-les-principes-quon-a-suivis-partout)
6. [Ce qu'on retient](#6-ce-quon-retient)
7. [Les limites](#7-les-limites)
8. [Répartition du travail et utilisation de l'IA](#8-répartition-du-travail-et-utilisation-de-lia)

---

## 1. Ce qu'il y a dans le dépôt

```
projet_pokemon/
├── README.md                     ← ce fichier
├── requirements.txt              ← paquets Python pour les scripts et les notebooks
├── docs/
│   ├── sources_donnees.md        ← chaque source : d'où elle vient, comment on l'a récupérée, ses limites
│   ├── pipeline.excalidraw       ← la pipeline complète et qui a fait quoi
│   ├── questions_par_onglet.excalidraw  ← les questions, réponses et méthodes, onglet par onglet
│   └── analyses.excalidraw       ← notre journal de bord : une carte par notebook
├── scripts/                      ← collecte des données (un script par source) + export vers le dashboard
├── data/
│   ├── raw/<source>/             ← données brutes (en partie versionnées, voir 3.3)
│   └── processed/                ← sorties des notebooks (non versionné, recréé par les notebooks)
├── notebooks/                    ← les 10 notebooks d'analyse, à lancer dans l'ordre (01 → 10)
└── app/                          ← le dashboard Dash (déployé sur Vercel)
    ├── dashboard.py              ← point d'entrée en local
    ├── index.py                  ← point d'entrée pour Vercel
    ├── pages/                    ← une page par onglet
    ├── data/                     ← les CSV dont le dashboard a besoin (versionnés)
    └── requirements.txt          ← paquets du dashboard seul
```

Les notebooks sont enregistrés **avec leurs sorties** (tableaux, graphiques) : on peut les lire directement sans rien relancer.

---

## 2. Les schémas Excalidraw

On a fait trois schémas pour organiser le travail. Pour les ouvrir : glisser le fichier sur [excalidraw.com](https://excalidraw.com) (ou l'extension Excalidraw de VS Code).

| Fichier | Ce qu'il montre | Quand le regarder |
|---|---|---|
| [`docs/pipeline.excalidraw`](docs/pipeline.excalidraw) | La pipeline complète : **sources → collecte et préparation → analyses → dashboard → réponse**. Pour chaque source, ce qu'on avait vérifié au départ (✅ complet, ⚠️ partiel, ❓ à vérifier). Pour chaque analyse, la méthode du cours entre crochets ([TP1] à [TP4], ou « hors cours ») et qui s'en occupe (👤 Luka, 👤 Lucas, 👥 les deux). En bas, la couverture des TP. | Pour avoir la vue d'ensemble et la répartition des tâches. C'est le schéma qu'on a fait en premier, avant de coder. |
| [`docs/questions_par_onglet.excalidraw`](docs/questions_par_onglet.excalidraw) | Une colonne par onglet du dashboard, une carte par question : la question, la réponse courte, les méthodes utilisées et les données. | Pour faire le lien entre une page du site et le notebook qui contient le calcul. |
| [`docs/analyses.excalidraw`](docs/analyses.excalidraw) | Notre journal de bord : une carte par notebook avec **ce qu'on a fait, ce qu'on a remarqué, ce qu'on a choisi et pourquoi**, et les points d'attention. Les flèches montrent quel notebook se sert des résultats de quel autre. | Pour suivre le raisonnement dans l'ordre où on l'a eu (il est daté, du 18/11 au 12/12). |

---

## 3. Lancer le projet

Il y a trois niveaux, du plus simple au plus complet.

### 3.1 Niveau 1 : regarder le site

Rien à installer : **https://projet-pokemon-gules.vercel.app/**

Les onglets : Accueil (calendrier de l'Avent avec 12 conclusions), Classement, Sur / sous-cotés, Design ou nostalgie, Les noms, Biologie, Le réseau, Le monde, Dans le temps, Méthodes.

### 3.2 Niveau 2 : le dashboard en local (sans retélécharger les données)

Les CSV dont le dashboard a besoin sont déjà dans `app/data/` : pas besoin de relancer les notebooks.

```bash
cd projet_pokemon
python3 -m venv .venv
.venv/bin/pip install -r app/requirements.txt
.venv/bin/python app/dashboard.py
```

Puis ouvrir http://127.0.0.1:8050.

(Sous Windows, remplacer `.venv/bin/python` par `.venv\Scripts\python`, et pareil pour `pip`.)

### 3.3 Niveau 3 : toute la chaîne (données → notebooks → dashboard)

On a travaillé sous Linux (Fedora) avec **Python 3.13**.

#### Étape 0 : l'environnement

```bash
cd projet_pokemon
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Le notebook 04 (les noms) a besoin du programme espeak-ng (transcription phonétique),
# qui ne s'installe pas avec pip :
sudo apt install espeak-ng      # Debian / Ubuntu
# sudo dnf install espeak-ng    # Fedora
# brew install espeak-ng        # macOS
```

#### Étape 1 : ce qui est déjà dans le dépôt, et ce qu'il faut télécharger

Les données qu'on **ne peut pas retélécharger à l'identique** sont versionnées (elles sont déjà là après le clone) :

| Dossier | Pourquoi il est versionné |
|---|---|
| `data/raw/johto_times_2025/` | votes relevés par nous dans la vidéo des résultats (OCR + lecture à l'œil) |
| `data/raw/pokemon_of_the_year_2020/` | le site officiel peut disparaître |
| `data/raw/starters/` | saisie à la main (refaisable avec `build_starters.py`) |
| `data/raw/annonces/` | événements relevés à la main dans Wikipedia |
| `data/raw/dictionnaire/` | dictionnaire anglais, pour avoir le même résultat sur toutes les machines |
| `data/raw/wikipedia/` | 1 h de collecte, et Wikimedia corrige parfois ses comptages (8 Mo) |

Tout le reste se retélécharge avec les scripts de `scripts/`, **depuis la racine du projet**, dans cet ordre :

```bash
.venv/bin/python scripts/download_pokeapi.py          # EN PREMIER : les numéros de Pokédex servent de clé à tous les autres
.venv/bin/python scripts/download_sprites.py          # ~130 Mo d'images, reprend où il s'est arrêté
.venv/bin/python scripts/build_starters.py            # (déjà versionné, optionnel)
.venv/bin/python scripts/download_reddit_2019.py
.venv/bin/python scripts/download_thetoyzone.py
.venv/bin/python scripts/download_google_trends.py    # TRÈS LONG (> 1 h), reprend où il s'est arrêté
.venv/bin/python scripts/download_community_days.py
.venv/bin/python scripts/download_sorties.py
.venv/bin/python scripts/download_naturalearth.py
.venv/bin/python scripts/download_poty_2020.py        # (déjà versionné, optionnel)
.venv/bin/python scripts/download_wikipedia_vues.py   # (déjà versionné, optionnel : ~1 h)
.venv/bin/python scripts/build_annonces.py            # (déjà versionné, optionnel)
```

Il manque volontairement `download_google_trends_bas.py` : il a besoin d'un fichier produit par le notebook 02, voir l'étape 2.

Le détail de chaque source (URL, méthode, contenu, limites) est dans [`docs/sources_donnees.md`](docs/sources_donnees.md). Nos données ont été récupérées les 16 et 17/11/2026 (le 05/12 pour Wikipedia).

**Attention à Google Trends.** On l'interroge avec `pytrends`, une bibliothèque non officielle archivée en 2024. Elle marchait encore en novembre 2026, mais Google limite fortement les requêtes (le script fait 12 s de pause entre deux lots et attend plus longtemps en cas de refus). En plus, Google Trends travaille sur un échantillon : une nouvelle collecte peut donner des valeurs un peu différentes des nôtres. Si la collecte bloque, le dashboard (niveau 2) et les notebooks enregistrés avec leurs sorties montrent nos résultats.

#### Étape 2 : les notebooks, dans l'ordre

Les notebooks lisent `../data/raw` et écrivent dans `../data/processed` : ils doivent tourner **depuis le dossier `notebooks/`** (c'est le cas par défaut dans Jupyter et dans VS Code avec notre réglage). On peut les ouvrir avec `.venv/bin/jupyter lab`, ou les exécuter en ligne de commande :

```bash
EXEC=".venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1"

$EXEC notebooks/01_table_maitre.ipynb
```

**Le notebook 02 se lance en deux fois**, parce que la deuxième collecte Google Trends dépend de lui :

1. lancer `02_popularite_sources.ipynb` : il écrit `data/processed/trends_a_recollecter.csv` (la liste des Pokémon du bas du classement à recollecter), puis s'arrête en erreur à la partie 4 parce que `data/raw/google_trends_bas/` n'existe pas encore. C'est normal ;
2. lancer la deuxième collecte (environ 165 lots, donc au moins 30 min, plus si Google refuse des requêtes) :
   ```bash
   .venv/bin/python scripts/download_google_trends_bas.py
   ```
3. relancer le notebook 02 en entier.

Puis le reste, dans l'ordre :

```bash
$EXEC notebooks/02_popularite_sources.ipynb
$EXEC notebooks/03_couleurs_sprites.ipynb    # k-means sur les 1 025 images : quelques minutes
$EXEC notebooks/04_noms.ipynb                # a besoin d'espeak-ng
$EXEC notebooks/05_sur_sous_cotes.ipynb
$EXEC notebooks/06_conception.ipynb
$EXEC notebooks/07_reseau.ipynb
$EXEC notebooks/08_pays.ipynb
$EXEC notebooks/09_temps.ipynb
$EXEC notebooks/10_biologie.ipynb
```

Les dépendances entre notebooks (d'où l'ordre) :

| Notebook | A besoin de |
|---|---|
| 01 Table maître | données brutes (PokéAPI, sondages, starters) |
| 02 Popularité | 01 + Google Trends (les deux collectes) + Johto Times + dictionnaire |
| 03 Couleurs | 01 + images |
| 04 Noms | 01, 02 (+ espeak-ng) |
| 05 Sur / sous-cotés | 01, 02 |
| 06 Conception | 01, 02, 03, 05 |
| 07 Réseau | 01, 02, 03, 05 |
| 08 Pays | 01, 02 + TheToyZone + Natural Earth |
| 09 Temps | 01, 02 + Wikipedia + événements |
| 10 Biologie | 01, 02, 03, 05 |

Toutes les étapes aléatoires (tirage des pixels, k-means, Louvain, node2vec, t-SNE, permutations) ont une **graine fixe** : en relançant sur les mêmes données, on retombe sur les mêmes résultats.

#### Étape 3 : mettre à jour le dashboard

```bash
.venv/bin/python scripts/exporter_dashboard.py   # copie les CSV utiles de data/processed vers app/data
.venv/bin/python app/dashboard.py                 # http://127.0.0.1:8050
```

`app/data/` est versionné (contrairement à `data/processed/`) pour que le site déployé sur Vercel ait toutes les analyses. Sur Vercel, le « Root Directory » est `app` et l'entrée est `app/index.py`.

---

## 4. La méthodologie et nos choix, notebook par notebook

Chaque notebook suit la même logique : on **découvre** les données avant de calculer, on fait l'analyse, puis une cellule **« Ce qu'on a fait et pourquoi »** explique chaque choix. Ce qui suit en est le résumé : le détail (et les chiffres) est dans les notebooks.

### 01 · La table maître (une ligne = un Pokémon)

**But :** une table de base avec les 1 025 espèces (clé : le numéro de Pokédex), leurs attributs (PokéAPI) et les sources de popularité qui ont déjà un numéro. **Méthodes :** découverte des données, jointures, contrôles de qualité [TP1].

- **Une seule forme par espèce (la forme par défaut).** Les sondages votent pour « le Pokémon », pas pour sa méga-évolution ou sa forme régionale. Avec plusieurs formes, un même Pokémon compterait plusieurs fois.
- **Le stade d'évolution calculé en remontant la lignée** (`evolves_from_species_id`), avec une catégorie à part « sans évolution » : beaucoup sont des légendaires, les mettre au stade 1 avec les débuts de lignée aurait mélangé deux choses.
- **Pas de score de popularité combiné.** Chaque source garde sa colonne : elles n'ont ni le même public ni la même taille, et une moyenne effacerait justement les différences qu'on veut étudier. C'est une décision qu'on a gardée dans tout le projet.
- **Jointures sur le numéro de Pokédex, vérifiées par les noms.** Pour Pokémon of the Year 2020, on a pris deux fichiers (l'Excel de Will Sutton et les listes extraites du site officiel) : les comparer ligne à ligne nous a fait trouver une faute de saisie sur Rayquaza dans l'Excel.
- **Chaque manquant expliqué**, pas seulement compté (un seul type, Reddit qui s'arrête à la génération 7…). Une case vide sans explication = une jointure ratée.
- **On garde les valeurs extrêmes** (Tukey sert à repérer, pas à supprimer : ce sont de vrais Pokémon), et une colonne `poids_plafonne` pour les 999,9 kg du jeu au lieu de les effacer.
- **Pas de mise à l'échelle dans la table** : la bonne transformation dépend de la méthode, chaque notebook fait la sienne.

### 02 · La popularité, source par source

**But :** mettre les quatre sources (Reddit 2019, Johto Times 2025, Google Trends, Pokémon of the Year 2020) sur une échelle commune et voir si elles sont d'accord. **Méthodes :** percentiles, Spearman, intervalle de Wilson [TP1 + hors cours].

- **Google Trends ne donne que du relatif** (5 termes par requête qui se partagent 100). On met dans chaque lot une même **ancre (Gengar)** et on divise par elle : tout le monde est exprimé « en fois Gengar ».
- **Une deuxième collecte pour le bas du classement.** Gengar prenait presque tout le lot, les Pokémon peu cherchés tombaient à 0 ou 1. On a recollecté le bas avec une ancre faible (Chuchmur), reliée à Gengar par une « échelle à deux barreaux » via Goupix, plus un lot de contrôle.
- **28 noms retirés de Google Trends** (Persian, Onix, Ditto, Mew…) parce que leurs recherches portaient sur le mot et pas sur le Pokémon. Règle : liste à la main + dictionnaire anglais, et on ne retire que si le percentile Google dépasse celui du Johto Times de plus de 0,35 (le 90e percentile de l'écart). Ils restent dans les sondages.
- **67 pays gardés** (moins de 25 % de zéros) : dans un pays presque vide, tous les Pokémon ont le même percentile.
- **Le percentile comme échelle commune** : « fait mieux que X % des Pokémon de la source » veut dire la même chose partout, et Pikachu ne déforme pas l'échelle. Pour comparer au Johto Times (qui ne donne que des parts **dans la génération**), on calcule aussi un percentile dans la génération.
- **Spearman partout** : on compare des classements, et les valeurs vont de 0,001 à 6 × Gengar (Pearson serait écrasé).
- **Wilson plutôt que l'intervalle classique** pour l'incertitude des sondages : les proportions sont minuscules (< 1 %), la formule classique peut donner des bornes négatives.
- **Populaire partout / quelque part / nulle part** : top 10 % de la génération dans chaque source, vérifié avec la borne basse de Wilson.

### 03 · Les couleurs, à partir des images

**But :** la couleur officielle de PokéAPI est trop grossière (Dracaufeu est « rouge »). On calcule nous-mêmes le nombre de couleurs, la couleur dominante et la part du corps de chaque couleur. **Méthodes :** k-means sur les pixels, coude et silhouette, CAH [TP2] ; ouverture morphologique [hors cours].

- **L'artwork officiel plutôt que les sprites de jeu** : même style pour toutes les générations, donc des couleurs comparables.
- **k-means sur les pixels (R, V, B)**, avec k = 8 pour tout le monde : coude et silhouette ne donnaient pas le même k selon le Pokémon, on a préféré un k assez grand pour ne rater aucune couleur, puis **fusionner les nuances** avec une CAH (lien moyen) sur les centres, coupée à un seuil de ΔE dans l'espace **Lab** (où la distance correspond à ce que voit l'œil, contrairement au RGB).
- **Enlever le contour noir du dessin par sa forme, pas par sa couleur** (un trait fin, contrairement aux vraies zones noires comme les oreilles de Pikachu) : ouverture morphologique sur le masque des pixels sombres. On a vérifié que le réglage du rayon change très peu les résultats.
- **Une graine par Pokémon** (graine + numéro) : sinon relancer une cellule au milieu changeait les tirages de tous les suivants.
- **On garde les deux couleurs** (officielle et calculée) : elles ne mesurent pas la même chose.

### 04 · Les noms (symbolique sonore, « Pokémonastics »)

**But :** retrouver le résultat de Kawahara et al. (2018), un nom japonais avec plus de consonnes voisées = un Pokémon plus lourd, puis le tester en français et en anglais, et voir si le son du nom joue sur la popularité. **Méthodes :** Spearman [TP1], test du signe, Mann-Whitney, correction de Holm [hors cours].

- **Japonais codé depuis les kana** (comme Kawahara), longueur en **mores**, consonnes voisées comptées avec le signe ゛ par décomposition Unicode.
- **Français et anglais via une transcription phonétique (espeak-ng)** : l'orthographe n'est pas la prononciation (le x de Ronflex, les lettres muettes). Vérifiée à la main sur un échantillon.
- **Le test le plus propre : chaque Pokémon contre sa pré-évolution** (test du signe sur les paires) : dans une paire, type, génération et design sont presque les mêmes et ne peuvent pas créer un faux lien.
- **Pour la popularité, le nom anglais d'abord** (les votants de Reddit et du Johto Times sont anglophones), le **percentile dans la génération** (sinon un faux lien passe par la génération, les noms s'allongent au fil du temps), et **Holm** parce qu'on fait des dizaines de tests.
- **On lit le rho, pas seulement la p-valeur** : avec 1 025 Pokémon, un lien minuscule devient « significatif ».

### 05 · Sur-cotés et sous-cotés

**But :** retirer les effets « évidents » (génération, stade, starter, légendaire, fabuleux, type) et regarder ce qui reste. **Méthodes :** régression linéaire et logistique, résidus [hors cours] ; top / flop [TP1].

- **Une régression par source**, et un Pokémon sur-coté dans toutes les sources est bien plus solide qu'un sur-coté chez un seul public.
- **Volontairement pas le design dans le modèle** (stats, taille, couleurs) : c'est ce qu'on veut retrouver dans les résidus.
- **Erreurs robustes HC3** (la variance n'est pas la même chez les légendaires et les autres) et **R² ajusté** pour comparer les modèles.
- **Le modèle a été corrigé en regardant les données** : bonus starter par stade (l'étape du milieu des starters est beaucoup moins aimée), stade 2 séparé en « milieu » et « final », catégorie à part pour les Pokémon placés au milieu à cause d'un bébé (Pikachu après Pichu), une indicatrice par type (le second type compte aussi).
- **Pokémon of the Year : régression logistique** (« publié ou non » est connu pour les 890 Pokémon votables, alors qu'on n'a que le top 30 de chaque région).

### 06 · Design ou nostalgie ?

**But :** les Pokémon ont-ils changé au fil des générations, et les récents sont-ils moins aimés à cause de leur design ou par nostalgie ? **Méthodes :** ACP, critère de Kaiser, cercles des corrélations [TP4] ; Kruskal-Wallis, Spearman [TP1] ; régressions emboîtées [hors cours].

- **Taille et poids en log**, et **standardisation avant l'ACP** (sinon le total des stats écrase la saturation juste à cause de l'unité). La teinte est laissée de côté : c'est un angle, 1° et 359° sont presque la même couleur.
- **Kruskal-Wallis et Spearman ensemble** : le premier dit si les générations diffèrent, le second s'il y a une tendance. Tendances refaites **sans légendaires et à stade égal**.
- **Trajectoire des centres des générations** dans le plan factoriel, avec les Pokémon en fond pour montrer que l'écart entre centres est petit devant l'étalement.
- **Le test central** : partir du modèle du notebook 05, ajouter l'apparence puis les stats, et mesurer de combien l'écart entre générations diminue. On écrit aussi ce que ça ne prouve pas (des différences qu'on ne mesure pas peuvent exister). En indice direct, le nombre de participants du Johto Times par génération.

### 07 · Le réseau de similarité

**But :** relier chaque Pokémon à ceux qui lui ressemblent et voir si la place dans le réseau dit quelque chose de la popularité. **Méthodes :** graphe kNN cosinus, node2vec, t-SNE [TP4] ; Louvain, centralités, comparaison à un graphe aléatoire, assortativité [TP3].

- **Un vecteur de 56 nombres** (types, stats, gabarit, couleur, forme, couleurs de l'image), **sans la popularité ni la génération** : sinon les populaires seraient voisins par construction.
- **Chaque bloc a le même poids** (divisé par la racine de son nombre de colonnes) : sinon les 18 colonnes de types pèseraient 9 fois plus que le gabarit.
- **kNN plutôt qu'un seuil** (tout le monde a des voisins), symétrisé, **k = 10** choisi avec un tableau de l'effet de k.
- **Comparaison à un graphe aléatoire G(n, m)** pour donner un sens au clustering et à la modularité.
- **Louvain pondéré, stabilité vérifiée sur 10 graines (ARI)**.
- **Tests sur les sources et sur les résidus du 05** (pour voir si un lien passe par des effets déjà connus), **Holm** sur les 42 tests de centralités, **permutations** pour l'assortativité.
- **t-SNE plutôt qu'ACP pour la carte** (il garde les voisinages), qualité mesurée avec la trustworthiness.

### 08 · La popularité par pays

**But :** le Pokémon préféré de chaque pays, des groupes de pays aux goûts proches, et les pays voisins aiment-ils les mêmes Pokémon ? **Méthodes :** k-means, CAH Ward, silhouette [TP2] ; MDS, t-SNE, Moran, LISA [TP4].

- **« Le plus cherché » ne distingue pas les pays** (Pikachu presque partout) : on passe à la **surreprésentation**, la définition de l'étude TheToyZone, pour pouvoir s'y comparer.
- **Retirer le fond commun avant de grouper** (on centre chaque Pokémon) : tous les pays cherchent à peu près la même chose.
- **Deux méthodes de clustering** (k-means et CAH Ward) : si les deux trouvent les mêmes groupes, on peut y croire davantage.
- **Le biais de langue** : on cherche les noms anglais, et en France ou en Allemagne la plupart des noms sont différents. On a refait les analyses sur les **Pokémon au nom identique dans 5 langues**, reclassés entre eux.
- **Moran et LISA avec les 4 plus proches voisins** (beaucoup de pays sont des îles ou n'ont pas de voisin parmi les 67), distances dans une projection à surfaces égales, 999 permutations. Robustesse : 3 à 6 voisins, sans l'Asie de l'Est, sans les Pokémon à pic suspect.
- **Une partie « ce qu'on peut conclure, et ce qu'on ne peut pas »** à la fin du notebook, parce que cette source a beaucoup de pièges.

### 09 · La popularité dans le temps

**But :** l'attention bouge-t-elle avec les événements (Pokémon GO, sorties des jeux, films, Community Days) ? **Source :** vues journalières des pages Wikipedia anglaises, 2015-2026. **Méthodes :** séries temporelles, k-means sur la forme des courbes [TP1, TP2] ; Mann-Whitney, test placebo, permutations [hors cours].

- **Explorer, puis confirmer.** Avec 1 025 séries sur 11 ans, on trouve forcément des coïncidences. Les trois questions testées (Pokémon GO, jeux, Community Days) et leur méthode ont été **fixées avant d'explorer** ; ce que l'exploration fait ressortir reste une piste.
- **Chaque Pokémon comparé à lui-même** (rapport après / avant) : un article propre et une redirection n'ont pas du tout le même niveau.
- **Les robots retirés avec une règle simple** (un pic d'un seul jour à plus de 10 fois la médiane du mois, entouré de jours normaux).
- **Un test placebo pour les jeux** : Mann-Whitney trouvait déjà des écarts « significatifs » à des dates sans aucun jeu, donc on juge l'écart par rapport à des fausses dates. Même idée (permutations) pour les Community Days.

### 10 · Biologie

**But :** le Feu est-il rouge ? Les Pokémon suivent-ils les lois des animaux ? Les conclusions de Le Vaillant (2020) tiennent-elles ? Les petits mignons sont-ils plus aimés ? Existe-t-il une typologie naturelle ? **Méthodes :** khi², Fisher + Holm, AFC [TP1] ; loi d'échelle en log, régressions [hors cours] ; k-means, GMM, DBSCAN, CAH Ward, silhouette [TP2].

- **Hypothèses posées à l'avance** (couples type ↔ couleur, conclusions de Le Vaillant, indice de « mignon » à poids égaux) : pas de piège « trouver puis tester ».
- **Type principal seulement pour les tests type × couleur**, sinon un Pokémon à deux types compterait deux fois.
- **Quatre méthodes de clustering** qui ne font pas les mêmes hypothèses : si elles ne s'accordent pas (ARI), il n'y a pas de structure solide.
- **Typologie refaite sans les statistiques** (une règle du jeu, pas de la biologie), et **comparée à des nuages sans groupes** (même moyenne, mêmes corrélations) : une silhouette « correcte » peut venir d'un simple nuage allongé coupé en deux.

---

## 5. Les principes qu'on a suivis partout

- **Ne jamais fusionner les sources de popularité** : sondages de fans (ce qu'on aime) et Google / Wikipedia (ce qu'on cherche ou lit) ne mesurent pas la même chose. On regarde à chaque fois si elles sont d'accord.
- **Des percentiles et Spearman** : les sources n'ont pas les mêmes unités, et les variables sont très asymétriques.
- **Comparer à génération égale** quand la question n'est pas la génération : c'est l'effet le plus fort, il crée de faux liens partout.
- **Regarder avant de calculer, et vérifier à l'œil** : des Pokémon tirés au hasard, les voisins de Pokémon connus, les cas extrêmes.
- **Des tests sans hypothèse de loi** quand on ne sait pas (Kruskal-Wallis, Mann-Whitney, permutations), et **Holm** dès qu'on fait beaucoup de tests.
- **Séparer explorer et tester** (notebooks 09 et 10).
- **Écrire ce qu'on ne peut pas conclure**, pas seulement ce qu'on trouve.
- **Reproductible** : graines fixes, données non retéléchargeables versionnées, collecte qui reprend où elle s'est arrêtée.

---

## 6. Ce qu'on retient

Le détail est sur le site (l'accueil résume 12 conclusions) et dans les parties « Ce qu'on retient » des notebooks. En gros :

- **Ce qui compte** : la **génération** (la 1re est la plus aimée, c'est l'effet le plus fort du projet), la **position dans la lignée** (la forme finale et la première plaisent, l'étape du milieu beaucoup moins, surtout chez les starters), être **starter**, et être **gros et fort** (les puissants plaisent, pas les petits mignons ; on aime les dragons, moins les insectes et les poissons, comme le trouvait Le Vaillant).
- **Ce qui ne compte presque pas** : le **design** n'explique qu'une toute petite part de l'écart entre générations (plutôt la nostalgie), la **couleur**, le **son du nom**, la **place dans le réseau** de ressemblance.
- **Par pays** : les goûts se ressemblent énormément, avec un grand axe géographique (Amérique latine contre Europe du Nord et Asie de l'Est) ; le favori de chaque pays n'est pas fiable.
- **Dans le temps** : Pokémon GO a été un choc énorme mais bref, les Community Days font monter le Pokémon quelques jours, puis plus rien.
- **Une grande partie de la popularité reste inexpliquée** par tout ce qu'on a mesuré.

---

## 7. Les limites

- **Publics anglophones** : Reddit, le Johto Times et Wikipedia sont anglophones, Google Trends est interrogé avec les noms anglais. Les pays qui écrivent dans un autre alphabet (Japon, Corée…) sont mal mesurés.
- **Pokémon of the Year 2020** : seul le top 30 de chaque région est publié (240 Pokémon), donc uniquement des Pokémon déjà populaires.
- **Reddit 2019** s'arrête à la génération 7.
- **Google et Wikipedia mesurent l'attention**, pas l'affection.
- **Google Trends** est échantillonné et la bibliothèque `pytrends` est archivée : une nouvelle collecte peut donner des chiffres un peu différents, ou ne plus marcher.

Le détail des limites de chaque source est dans [`docs/sources_donnees.md`](docs/sources_donnees.md).

---

## 8. Répartition du travail et utilisation de l'IA

La répartition détaillée est sur [`docs/pipeline.excalidraw`](docs/pipeline.excalidraw) (👤 Luka, 👤 Lucas, 👥 les deux). En gros :

- **Luka** : attributs PokéAPI et table maître, couleurs des images (03), noms (04), sur / sous-cotés (05), design ou nostalgie (06), réseau (07), squelette du dashboard et pages correspondantes ;
- **Lucas** : sondages, Google Trends, Wikipedia et événements (collecte), contrôles de qualité, Pokémon of the Year 2020, pays (08), temps (09), biologie (10) ;
- **les deux** : la jointure et les contrôles du notebook 01, la relecture croisée et la cohérence entre notebooks et pages.

**Utilisation de l'IA :** on a utilisé Claude **uniquement pour la création du site** (le dashboard Dash dans `app/` : mise en page, thème, graphiques interactifs) et l'aide à l'application pour les algos qu'on avait pas vu en cours. L'idée c'atait vraiment de challenger Claude sur différents aspects et de nous challenger nous mêmes. On voulait répondre à certaines questions qu'on se posaient mais on avait besoin de plus de ressources (connaissances) pour y répondre, c'est là on a demandé à Claude ce qu'on pouvait utiliser et pourquoi ? Ensuite nous l'avons mis en pratique. La collecte des données, les analyses, les choix de méthode et les conclusions des notebooks sont notre travail. Claude a aussi servi pour la mise en page du rapport (pour qu'il soit beau).

**Le site :** https://projet-pokemon-gules.vercel.app/
