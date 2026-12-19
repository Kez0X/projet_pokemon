# Lancer le projet

Ce tutoriel accompagne le [README](README.md). Le plus simple reste de regarder le site en ligne : **https://projet-pokemon-gules.vercel.app/**

Il y a trois niveaux, du plus simple au plus complet.

## 1. Niveau 1 : regarder le site

Rien à installer : **https://projet-pokemon-gules.vercel.app/**

Les onglets : Accueil (calendrier de l'Avent avec 16 conclusions), Classement, Sur / sous-cotés, Design ou nostalgie, Les noms, Biologie, Le réseau, Le monde, Dans le temps, Méthodes.

## 2. Niveau 2 : le dashboard en local (sans retélécharger les données)

Les CSV dont le dashboard a besoin sont déjà dans `app/data/` : pas besoin de relancer les notebooks.

```bash
cd projet_pokemon
python3 -m venv .venv
.venv/bin/pip install -r app/requirements.txt
.venv/bin/python app/dashboard.py
```

Puis ouvrir http://127.0.0.1:8050.

(Sous Windows, remplacer `.venv/bin/python` par `.venv\Scripts\python`, et pareil pour `pip`.)

## 3. Niveau 3 : toute la chaîne (données → notebooks → dashboard)

On a travaillé sous Linux (Fedora) avec **Python 3.13**.

### Étape 0 : l'environnement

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

### Étape 1 : ce qui est déjà dans le dépôt, et ce qu'il faut télécharger

Les données qu'on **ne peut pas retélécharger à l'identique** sont versionnées (elles sont déjà là après le clone) :

| Dossier | Pourquoi il est versionné |
|---|---|
| `data/raw/johto_times_2025/` | votes relevés par nous dans la vidéo des résultats (OCR + lecture à l'œil) |
| `data/raw/pokemon_of_the_year_2020/` | le site officiel peut disparaître |
| `data/raw/starters/` | saisie à la main (refaisable avec `build_starters.py`) |
| `data/raw/annonces/` | événements relevés à la main dans Wikipedia |
| `data/raw/dictionnaire/` | dictionnaire anglais, pour avoir le même résultat sur toutes les machines |
| `data/raw/wikipedia/` | 1 h de collecte, et Wikimedia corrige parfois ses comptages (8 Mo) |
| `data/raw/google_trends/` et `data/raw/google_trends_bas/` | plusieurs heures de collecte, Google Trends échantillonne (une nouvelle collecte donne d'autres valeurs) et `pytrends` est archivée (26 Mo) |

**Archive envoyée par mail** : pour tenir dans la limite de taille, elle ne contient pas les deux collectes Google Trends ni les vues Wikipedia. Elles sont dans le dépôt GitHub (https://github.com/Kez0X/projet_pokemon) : le plus simple est de cloner le dépôt, ou de copier `data/raw/google_trends/`, `data/raw/google_trends_bas/` et `data/raw/wikipedia/` depuis le dépôt dans l'archive décompressée. Ils ne servent qu'à relancer les notebooks (niveau 3), pas au site ni au dashboard en local.

Tout le reste se retélécharge avec les scripts de `scripts/`, **depuis la racine du projet**, dans cet ordre :

```bash
.venv/bin/python scripts/download_pokeapi.py          # EN PREMIER : les numéros de Pokédex servent de clé à tous les autres
.venv/bin/python scripts/download_sprites.py          # ~130 Mo d'images, reprend où il s'est arrêté
.venv/bin/python scripts/build_starters.py            # (déjà versionné, optionnel)
.venv/bin/python scripts/download_reddit_2019.py
.venv/bin/python scripts/download_thetoyzone.py
.venv/bin/python scripts/download_google_trends.py    # (déjà versionné, optionnel : > 1 h)
.venv/bin/python scripts/download_community_days.py
.venv/bin/python scripts/download_sorties.py
.venv/bin/python scripts/download_naturalearth.py
.venv/bin/python scripts/download_poty_2020.py        # (déjà versionné, optionnel)
.venv/bin/python scripts/download_wikipedia_vues.py   # (déjà versionné, optionnel : ~1 h)
.venv/bin/python scripts/build_annonces.py            # (déjà versionné, optionnel)
```

La deuxième collecte (`download_google_trends_bas.py`, déjà versionnée elle aussi) n'est pas dans la liste : elle a besoin d'un fichier produit par le notebook 02, voir l'étape 2.

Le détail de chaque source (URL, méthode, contenu, limites) est dans [`docs/sources_donnees.md`](docs/sources_donnees.md). Nos données ont été récupérées les 16 et 17/11/2026 (le 05/12 pour Wikipedia).

**Attention à Google Trends.** On l'interroge avec `pytrends`, une bibliothèque non officielle archivée en 2024. Elle marchait encore en novembre 2026, mais Google limite fortement les requêtes (le script fait 12 s de pause entre deux lots et attend plus longtemps en cas de refus). En plus, Google Trends travaille sur un échantillon : une nouvelle collecte peut donner des valeurs un peu différentes des nôtres. C'est pour ça que nos deux collectes sont versionnées : **il n'y a pas besoin de les relancer** pour retrouver nos résultats.

### Étape 2 : les notebooks, dans l'ordre

Les notebooks lisent `../data/raw` et écrivent dans `../data/processed` : ils doivent tourner **depuis le dossier `notebooks/`** (c'est le cas par défaut dans Jupyter et dans VS Code avec notre réglage). On peut les ouvrir avec `.venv/bin/jupyter lab`, ou les exécuter en ligne de commande :

```bash
EXEC=".venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1"

$EXEC notebooks/01_table_maitre.ipynb
```

Avec les collectes Google Trends versionnées, le notebook 02 se lance normalement. **Seulement si on refait les collectes Google Trends**, il se lance en deux fois, parce que la deuxième collecte dépend de lui :

1. supprimer `data/raw/google_trends_bas/`, puis lancer `02_popularite_sources.ipynb` : il écrit `data/processed/trends_a_recollecter.csv` (la liste des Pokémon du bas du classement à recollecter), puis s'arrête en erreur à la partie 4 parce que `data/raw/google_trends_bas/` n'existe pas encore. C'est normal ;
2. lancer la deuxième collecte (environ 165 lots, donc au moins 30 min, plus si Google refuse des requêtes) :
   ```bash
   .venv/bin/python scripts/download_google_trends_bas.py
   ```
3. relancer le notebook 02 en entier.

Puis le reste, dans l'ordre :

```bash
$EXEC notebooks/02_popularite_sources.ipynb    # Google Trends est versionné : se lance d'une traite
$EXEC notebooks/03_couleurs_sprites.ipynb    # k-means sur les 1 025 images : quelques minutes
$EXEC notebooks/04_noms.ipynb                # a besoin d'espeak-ng
$EXEC notebooks/05_sur_sous_cotes.ipynb
$EXEC notebooks/06_conception.ipynb
$EXEC notebooks/07_reseau.ipynb
$EXEC notebooks/08_pays.ipynb
$EXEC notebooks/09_temps.ipynb
$EXEC notebooks/10_biologie.ipynb
$EXEC notebooks/11_classement.ipynb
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
| 11 Classement | 01, 02 + Wikipedia (versionné) |

Toutes les étapes aléatoires (tirage des pixels, k-means, Louvain, node2vec, t-SNE, permutations) ont une **graine fixe** : en relançant sur les mêmes données, on retombe sur les mêmes résultats.

### Étape 3 : mettre à jour le dashboard

```bash
.venv/bin/python scripts/exporter_dashboard.py   # copie les CSV utiles de data/processed vers app/data
.venv/bin/python app/dashboard.py                 # http://127.0.0.1:8050
```

`app/data/` est versionné (contrairement à `data/processed/`) pour que le site déployé sur Vercel ait toutes les analyses. Sur Vercel, le « Root Directory » est `app` et l'entrée est `app/index.py`.
