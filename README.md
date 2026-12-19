# Projet AD : qu'est-ce qui rend un Pokémon populaire ?

Projet en binôme (Luka Baudrant, Lucas Provost) du cours de DAD (M2). On a voulu appliquer les méthodes vues en cours et en TP (exploration, clustering, réseaux, transformations) à une question simple : **qu'est-ce qui fait qu'un Pokémon est aimé plutôt qu'un autre ?** La génération, le stade d'évolution, le fait d'être un starter ou un légendaire, le design, la couleur, le son du nom, la place parmi les Pokémon qui lui ressemblent, le pays, les événements (jeux, films, Pokémon GO)…

Le rendu final est un dashboard Dash, « Le Pokédex de Noël ».

> **Le plus simple pour voir le projet : le site est en ligne, rien à installer.**
> Le site : **https://projet-pokemon-gules.vercel.app/**
>
> Le code source : **https://github.com/Kez0X/projet_pokemon**
>
> Toutes les analyses y sont, une page par question, et la page **Méthodes** récapitule les méthodes du cours utilisées. Ce README sert à comprendre comment on a travaillé, pourquoi on a fait ces choix, et à tout relancer chez soi si besoin.

---

## Sommaire

1. [Ce qu'il y a dans le dépôt](#1-ce-quil-y-a-dans-le-dépôt)
2. [Les schémas Excalidraw](#2-les-schémas-excalidraw)
3. [Lancer le projet](#3-lancer-le-projet) (le site, et le tutoriel [`LANCEMENT.md`](LANCEMENT.md))
4. [La méthodologie et nos choix, notebook par notebook](#4-la-méthodologie-et-nos-choix-notebook-par-notebook)
5. [Les principes qu'on a suivis partout](#5-les-principes-quon-a-suivis-partout)
6. [Ce qu'on retient](#6-ce-quon-retient)
7. [Les limites](#7-les-limites)
8. [Répartition du travail et utilisation de l'IA](#8-répartition-du-travail-et-utilisation-de-lia)

---

## 1. Ce qu'il y a dans le dépôt

```
projet_pokemon/
├── README.md                     ← ce fichier (le rapport)
├── rapport.pdf                   ← le même rapport, mis en page en PDF
├── rapport/                      ← de quoi régénérer le PDF (python3 rapport/build.py)
├── LANCEMENT.md                  ← le tutoriel pour lancer le projet
├── requirements.txt              ← paquets Python pour les scripts et les notebooks
├── docs/
│   ├── sources_donnees.md        ← chaque source : d'où elle vient, comment on l'a récupérée, ses limites
│   ├── pipeline.excalidraw       ← la pipeline complète et qui a fait quoi
│   ├── questions_par_onglet.excalidraw  ← les questions, réponses et méthodes, onglet par onglet
│   └── analyses.excalidraw       ← notre journal de bord : une carte par notebook
├── scripts/                      ← collecte des données (un script par source) + export vers le dashboard
├── data/
│   ├── raw/<source>/             ← données brutes (en partie versionnées, voir LANCEMENT.md)
│   └── processed/                ← sorties des notebooks (non versionné, recréé par les notebooks)
├── notebooks/                    ← les 11 notebooks d'analyse, à lancer dans l'ordre (01 → 11)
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

On a fait trois schémas pour organiser le travail, et on les a tenus à jour jusqu'à la fin (dernière mise à jour le 14/12 : état final des sources sur la pipeline, chiffres alignés sur les notebooks, questions qu'on n'a finalement pas traitées signalées comme telles). Pour les ouvrir : glisser le fichier sur [excalidraw.com](https://excalidraw.com) (ou l'extension Excalidraw de VS Code).

| Fichier | Ce qu'il montre | Quand le regarder |
|---|---|---|
| [`docs/pipeline.excalidraw`](docs/pipeline.excalidraw) | La pipeline complète : **sources → collecte et préparation → analyses → dashboard → réponse**. Pour chaque source, ce qu'on avait vérifié au départ (complet, partiel ou à vérifier). Pour chaque analyse, la méthode du cours entre crochets ([TP1] à [TP4], ou « hors cours ») et qui s'en occupe (Luka, Lucas ou les deux). En bas, la couverture des TP. | Pour avoir la vue d'ensemble et la répartition des tâches. C'est le schéma qu'on a fait en premier, avant de coder. |
| [`docs/questions_par_onglet.excalidraw`](docs/questions_par_onglet.excalidraw) | Une colonne par onglet du dashboard, une carte par question : la question, la réponse courte, les méthodes utilisées et les données. | Pour faire le lien entre une page du site et le notebook qui contient le calcul. |
| [`docs/analyses.excalidraw`](docs/analyses.excalidraw) | Notre journal de bord : une carte par notebook avec **ce qu'on a fait, ce qu'on a remarqué, ce qu'on a choisi et pourquoi**, et les points d'attention. Les flèches montrent quel notebook se sert des résultats de quel autre. | Pour suivre le raisonnement dans l'ordre où on l'a eu (il est daté, du 18/11 au 14/12). |

---

## 3. Lancer le projet

**Le projet se voit directement sur le site, sans rien installer : https://projet-pokemon-gules.vercel.app/**

Pour le lancer chez soi (le dashboard en local en trois commandes, ou toute la chaîne : téléchargement des sources, notebooks dans l'ordre, export vers le dashboard), tout est expliqué pas à pas dans [`LANCEMENT.md`](LANCEMENT.md).

---

## 4. La méthodologie et nos choix, notebook par notebook

Le détail complet (chaque étape, chaque chiffre, chaque graphique) est dans les notebooks, dans les cellules **« Ce qu'on a fait et pourquoi »**. Ici on résume le raisonnement : la question qu'on s'est posée, ce qu'on a vu dans les données, et ce qu'on a choisi de faire en conséquence. Entre crochets, la partie du cours ([TP1] exploration, [TP2] clustering, [TP3] réseaux, [TP4] transformations) ou [hors cours].

### 01 · La table maître ([`notebooks/01_table_maitre.ipynb`](notebooks/01_table_maitre.ipynb))

**La question :** comment avoir une table propre, une ligne par Pokémon, dont toutes les analyses peuvent partir ? [TP1]

1. **Les formes.** On a vu que la taille et le poids sont rangés par forme (méga-évolutions, formes régionales), pas par espèce. On garde la forme par défaut, parce que les sondages votent pour « le Pokémon » et qu'avec plusieurs formes un même Pokémon compterait plusieurs fois.
2. **Le stade d'évolution.** Il n'existe pas dans PokéAPI, donc on le calcule en remontant la lignée (`evolves_from_species_id`). On a vu que 201 Pokémon n'évoluent pas, dont 84 légendaires ou fabuleux : on les met dans une catégorie « sans évolution », sinon ils brouillent la comparaison des stades. On garde les bébés tels quels (Pichu stade 1, Pikachu stade 2), comme les joueurs voient la lignée.
3. **Les sources de popularité.** On ne fait pas de score unique : les sources n'ont ni le même public ni la même taille, et une moyenne effacerait les différences qu'on veut étudier. Les jointures se font sur le numéro de Pokédex, vérifiées en comparant les noms. Pour Pokémon of the Year 2020, comparer l'Excel et le site officiel nous a fait trouver une faute de saisie sur Rayquaza.
4. **La qualité (démarche du TP1).** On explique chaque manquant au lieu de le compter (un seul type, Reddit qui s'arrête à la génération 7…) : une case vide sans explication voudrait dire une jointure ratée. On garde les valeurs extrêmes (Tukey sert à repérer, et ce sont de vrais Pokémon) et on ajoute une colonne `poids_plafonne` pour les 999,9 kg du jeu. Pas de mise à l'échelle dans la table : elle dépend de la méthode, chaque notebook fait la sienne.

### 02 · La popularité, source par source ([`notebooks/02_popularite_sources.ipynb`](notebooks/02_popularite_sources.ipynb))

**La question :** quatre sources (Reddit 2019, Johto Times 2025, Google Trends, Pokémon of the Year 2020) sans les mêmes unités : comment les comparer sans les fusionner ?

1. **Google Trends n'est que relatif** (5 termes par requête qui se partagent 100). On a mis le même Pokémon, Gengar, dans chaque requête et divisé par lui : tout est exprimé « en fois Gengar ». En vérifiant la collecte, on a vu qu'un lot vaut soit 100 soit 0 : un 0 partout veut dire « pas assez de recherches », pas « personne n'aime ».
2. **Des noms qui sont des mots.** En haut du classement, on a vu Persian, Durant, Onix (la voiture)… On les a d'abord gardés avec une étiquette, mais ils faussaient tout par pays (Persian « le plus cherché » de 15 pays). On retire donc 28 noms de Google Trends : une liste à la main, complétée par le dictionnaire anglais, avec une règle mesurable (percentile Google au-dessus de celui du Johto Times de plus de 0,35, le 90e percentile de l'écart). Ils restent dans les sondages.
3. **Gengar était une ancre trop forte** : 89 % de chaque requête en médiane, donc les Pokémon peu cherchés tombaient à 0. On a recollecté les 645 Pokémon du bas avec une ancre faible (Chuchmur), reliée à Gengar par Goupix (une liaison directe aurait fait ~26 % d'erreur d'arrondi), avec un lot de contrôle. Les 0 des recollectés passent de 12 % à 5 %, et on a découvert que la première collecte défavorisait les Pokémon rangés à côté d'une star.
4. **Une échelle commune : le percentile.** « Fait mieux que X % des Pokémon de la source » veut dire la même chose partout, et Pikachu ne déforme pas l'échelle. On garde 67 pays (moins de 25 % de 0), seuil choisi avant de voir le résultat. Pour comparer au Johto Times (parts dans la génération), on calcule aussi un percentile dans la génération.
5. **L'incertitude des sondages** : intervalle de Wilson [hors cours], parce que les proportions sont minuscules et que l'intervalle classique donne des bornes négatives. Reddit est fiable en haut (2 points) et flou en bas (~25 points) : c'est pour ça que « populaire » veut dire top 10 % de la génération.
6. **L'accord** [TP1, Spearman, parce qu'on compare des classements] : les deux sondages sont très d'accord (0,87), Google moins (0,57 et 0,64). Les plus gros désaccords montrent que Google mesure l'attention (Pokémon utiles en jeu, légendaires à chasser), pas l'affection. Résultat : 48 Pokémon populaires partout, 132 quelque part, 845 nulle part, et seulement 24 changements avec la borne basse de Wilson.

### 03 · Les couleurs, à partir des images ([`notebooks/03_couleurs_sprites.ipynb`](notebooks/03_couleurs_sprites.ipynb))

**La question :** la couleur officielle est trop grossière (Dracaufeu est « rouge ») : combien de couleurs a vraiment chaque Pokémon, et laquelle domine ?

1. **Le k-means sur les pixels** [TP2] : chaque pixel est un point (R, V, B), les centres sont la palette. Le coude et la silhouette ne donnaient pas le même k selon le Pokémon (2 pour Pikachu, 10 pour Dracaufeu), donc on prend k = 8 pour tout le monde et on fusionne ensuite les nuances, plutôt que de chercher un k instable par Pokémon.
2. **Fusionner les nuances** : CAH (lien moyen) [TP2] sur les centres, coupée à un seuil de distance dans l'espace Lab [hors cours], parce qu'en RGB la distance ne correspond pas à ce que voit l'œil.
3. **Le contour noir** comptait comme une couleur chez presque tous les Pokémon. Une première version enlevait la couleur la plus sombre et enlevait aussi les oreilles de Pikachu. On a donc repéré le contour par sa forme (un trait fin) avec une ouverture morphologique [hors cours], et vérifié que le réglage change très peu les résultats.
4. **Reproductible** : au début, relancer une cellule changeait les pixels tirés pour tous les Pokémon suivants, donc chaque Pokémon a sa propre graine.
5. **Ce que ça donne** : 3 couleurs importantes en médiane, de 2,7 en génération 1 à environ 3,7 en génération 9. Notre couleur dominante ne tombe sur la couleur officielle que dans 51 % des cas : elles ne mesurent pas la même chose, on garde les deux.

### 04 · Les noms ([`notebooks/04_noms.ipynb`](notebooks/04_noms.ipynb))

**La question :** un nom « dur » fait-il un Pokémon plus lourd (Kawahara et al., 2018, en japonais) ? Et en français, en anglais ? Le son du nom joue-t-il sur la popularité ?

1. **Le japonais** est codé depuis les kana, comme Kawahara : longueur en mores, consonnes voisées comptées avec le signe ゛. On retrouve son résultat : 16 kg en médiane sans consonne voisée, 55 kg avec deux.
2. **Le français et l'anglais** : une première version codait les lettres, avec des erreurs (le x de Ronflex, les lettres muettes). On passe par une transcription phonétique (espeak-ng) [hors cours], vérifiée à la main. Même sens en anglais (plus faible), très faible en français.
3. **Le test le plus propre** : chaque Pokémon contre sa pré-évolution, avec un test du signe [hors cours], parce que dans une paire le type, la génération et le design ne changent presque pas. Le nom s'allonge en évoluant dans 90 % des paires en japonais, 76 % en anglais, 67 % en français.
4. **La popularité** : on teste d'abord le nom anglais, celui que voient les votants. Une première version trouvait un lien avec Reddit, qui venait en fait de la génération (les noms s'allongent, les récents sont moins aimés) : avec le percentile dans la génération, il disparaît. Correction de Holm [hors cours] parce qu'on fait des dizaines de tests. Résultat : presque rien.

### 05 · Sur-cotés et sous-cotés ([`notebooks/05_sur_sous_cotes.ipynb`](notebooks/05_sur_sous_cotes.ipynb))

**La question :** une fois retirés les effets évidents (génération, stade, starter, légendaire, fabuleux, type), qui est plus ou moins aimé que prévu ?

1. **Une régression linéaire par source** [hors cours] : le résidu (réel − prévu) dit si un Pokémon est sur- ou sous-coté. On ne met volontairement pas le design dans le modèle, puisque c'est ce qu'on veut retrouver dans les résidus. Erreurs robustes (HC3) et R² ajusté pour comparer les modèles.
2. **Le modèle corrigé en regardant les données** : on a vu que l'étape du milieu des starters est beaucoup moins aimée que les deux autres, donc un bonus starter par stade. Puis que c'est vrai hors starters aussi : on sépare « milieu » et « forme finale » (le R² ajusté gagne 6 à 9 points dans les sondages), et on met à part les Pokémon placés au milieu à cause d'un bébé.
3. **Pokémon of the Year** : régression logistique [hors cours], parce qu'on ne connaît que « publié ou non ».
4. **Ce que ça donne** : les effets attendus expliquent environ 38 à 46 % de la popularité selon la source. Les sondages ne sont pas d'accord sur les légendaires (moins aimés sur Reddit, plus au Johto Times). Les sur-cotés partout (Zorua, Lucario, Rocabot…) sont jugés avec le même seuil de 10 % qu'au notebook 02.

### 06 · Design ou nostalgie ? ([`notebooks/06_conception.ipynb`](notebooks/06_conception.ipynb))

**La question :** les Pokémon ont-ils changé au fil des générations, et les récents sont-ils moins aimés à cause de leur design ?

1. **Les tendances** : Kruskal-Wallis [hors cours] pour « les générations diffèrent-elles ? » et Spearman [TP1] pour « ça monte ou ça descend ? », refaits sans légendaires et à stade égal. Les récents ont plus de couleurs et sont un peu plus forts, pas plus grands.
2. **L'ACP** [TP4] sur 12 attributs (log pour la taille et le poids, standardisation, sans la teinte qui est un angle) : 1er axe « gros et fort », 2e « coloré ». La trajectoire des centres des générations glisse vers « plus fort et plus coloré ».
3. **Le test central** : dans un modèle qui part des effets attendus du notebook 05, on ajoute l'apparence puis les stats [hors cours, régressions emboîtées]. Le design n'explique que 2 à 4 % de l'écart entre générations. Un indice direct va dans le même sens : les participants du Johto Times baissent à chaque génération (14 478 pour Kanto, 9 254 pour Paldea). Ça ne prouve pas la nostalgie, juste que ce n'est pas le design qu'on mesure.

### 07 · Le réseau de ressemblance ([`notebooks/07_reseau.ipynb`](notebooks/07_reseau.ipynb))

**La question :** les Pokémon qui se ressemblent sont-ils aimés pareil, et la place dans le réseau compte-t-elle ?

1. **Le vecteur** : types, stats, gabarit, couleur, forme, couleurs de l'image, **sans la popularité ni la génération** (sinon les populaires seraient voisins par construction). Chaque bloc a le même poids, sinon les 18 colonnes de types pèseraient 9 fois plus que le gabarit.
2. **Le graphe** [TP4] : 10 plus proches voisins (similarité cosinus), choisi avec un tableau de l'effet de k. Comparé à un graphe aléatoire de même taille [TP3] : beaucoup plus de triangles (0,33 contre 0,01), donc de vraies familles.
3. **Les communautés** : Louvain [TP3], stable sur 10 graines. Elles diffèrent en popularité (Kruskal-Wallis [hors cours]), mais plus du tout sur les résidus du 05 après Holm : ça passait par le type.
4. **Centralités et voisins** [TP3] : être central ou original ne change rien (rho de 0,15 au plus après Holm). Les populaires ont des voisins populaires (test par permutation [hors cours]), mais beaucoup moins une fois les effets attendus retirés. node2vec et t-SNE [TP4] pour la carte.

### 08 · La popularité par pays ([`notebooks/08_pays.ipynb`](notebooks/08_pays.ipynb))

**La question :** chaque pays a-t-il son Pokémon préféré, des pays ont-ils les mêmes goûts, et les voisins aiment-ils les mêmes Pokémon ?

1. **Le plus cherché** : Pikachu dans 62 pays sur 67, donc ça ne distingue pas les pays. On passe à la surreprésentation (comme TheToyZone). On a vu que les plus gros favoris sont des mots locaux (Brionne est une ville de l'Eure) : on ignore les pics au-dessus de ×10. L'accord avec TheToyZone n'est que de 15 % (7 fois plus que le hasard). Les favoris restent une illustration.
2. **Les groupes de pays** : on retire d'abord le goût commun à tous les pays, puis k-means et CAH Ward [TP2] pour voir si deux méthodes trouvent les mêmes groupes, et MDS et t-SNE [TP4].
3. **Le biais de langue** : on cherche les noms anglais, et le groupe France-Allemagne-Suisse-Autriche venait de là. On refait tout sur les Pokémon au nom identique dans 5 langues : il reste deux familles solides, l'Amérique hispanophone et l'Asie de l'Est.
4. **Moran et LISA** [TP4], avec les 4 plus proches voisins (beaucoup de pays sont des îles) et 999 permutations : les voisins se ressemblent (Moran 0,82 sans le biais de langue), et la génération 1 est plus cherchée en Amérique du Sud qu'en Asie de l'Est (0,78). Robuste avec 3 à 6 voisins et sans l'Asie de l'Est. Une ancienne mesure de la nostalgie suivait Pikachu et cachait ce résultat.

### 09 · La popularité dans le temps ([`notebooks/09_temps.ipynb`](notebooks/09_temps.ipynb))

**La question :** l'attention (vues Wikipedia anglais, 2015-2026) bouge-t-elle avec les événements ?

1. **Explorer puis confirmer** : avec 1 025 séries sur 11 ans, on trouve forcément des coïncidences. Les trois questions testées (Pokémon GO, sorties des jeux, Community Days) et leur méthode ont été fixées avant d'explorer ; le reste (films, annonces, familles de courbes avec un k-means [TP2]) reste une piste.
2. **Les pièges** : les niveaux d'un article et d'une redirection ne se comparent pas, donc chaque Pokémon est comparé à lui-même. Les pics d'un seul jour (robots) sont remplacés par la médiane.
3. **Les tests** [hors cours] : chaque cause de pic comparée à des dates tirées au hasard. Pour les jeux, Mann-Whitney trouvait des écarts même à des dates sans jeu, donc test placebo. Pour les Community Days, test par permutation.
4. **Ce que ça donne** : Pokémon GO ×20 pour la génération 1 en juillet 2016, effacé en six mois ; un jeu qui reprend une génération donne peut-être +20 %, seul Diamant Étincelant / Perle Scintillante est net ; un Community Day fait +28 % pendant trois jours. C'est de l'attention, pas de l'affection.

### 10 · Biologie ([`notebooks/10_biologie.ipynb`](notebooks/10_biologie.ipynb))

**La question :** le Feu est-il rouge ? Les Pokémon suivent-ils les lois des animaux ? Les conclusions de Le Vaillant (2020) tiennent-elles ? Les petits mignons sont-ils plus aimés ? Existe-t-il une typologie naturelle ?

1. **Des hypothèses posées avant de regarder** (couples type et couleur, conclusions de Le Vaillant, indice de « mignon » à poids égaux), pour ne pas tomber dans le piège « trouver puis tester » vu au notebook 09.
2. **Types et couleurs** : type principal seulement (sinon un Pokémon compterait deux fois), khi² [TP1], Fisher et Holm [hors cours], AFC [hors cours]. Le Feu est rouge (59 % contre 6 %), la Plante verte, l'Eau bleue, surtout dans la couleur officielle.
3. **Loi d'échelle** en log [hors cours] : pente 1,75 au lieu de 3 pour des animaux, sans effet sur la popularité.
4. **Le Vaillant et le mignon** : avec nos contrôles (stade, starter, légendaire, fabuleux) et type et forme du corps à la place de son classement par animal, les dragons sont plus aimés (+17 à +22 points), les insectes et les poissons moins ; à puissance égale, le « mignon » n'apporte rien.
5. **La typologie** : quatre méthodes de clustering [TP2] (k-means, CAH Ward, GMM, DBSCAN) qui ne s'accordent pas. Comme les stats sont une règle du jeu et pas de la biologie, on a refait la typologie sans elles, et comparé la silhouette à celle de nuages sans aucun groupe : pas mieux. Il n'y a pas de familles naturelles, juste un continuum de petit à grand.

### 11 · Le classement ([`notebooks/11_classement.ipynb`](notebooks/11_classement.ipynb))

**La question :** qui sont les Pokémon les plus aimés, et à quel point ce classement est-il solide ?

1. **Présenter les sources avant de classer** : trois sondages mesurent l'affection, Google l'attention, et le Johto Times et Pokémon of the Year ne se comparent que dans une génération. Pas de score unique (il mélangerait affection et attention, et avantagerait les Pokémon couverts par plus de sources). Wikipedia n'est pas une source de classement : 61 % des redirections ont 0 vue par jour depuis 2023, et les 58 articles propres sont réservés aux Pokémon célèbres.
2. **L'incertitude des places** : on rejoue le sondage Reddit 2 000 fois (tirage multinomial) [hors cours]. Dracaufeu est premier dans 87 % des tirages, devant Ectoplasma ; dès la 5e place l'ordre est flou, et le bas du classement ne veut presque rien dire.
3. **La concentration** : courbe de Lorenz et indice de Gini [hors cours]. 10 % des Pokémon reçoivent 56 % des votes ; les recherches sont dominées par une superstar (Pikachu, 8 % de toute l'attention).
4. **Accords et désaccords** [TP1, Spearman, dans la génération] : les sondages sont très d'accord (0,87), Google beaucoup moins (0,57 et 0,64) : chercher un Pokémon n'est pas l'aimer.
5. **2019 → 2025** : le classement est stable (0,82 à 0,92 par génération). Un test posé à l'avance sur une source indépendante (l'attention Wikipedia) ne confirme pas les mouvements apparents (Spearman 0,00) : on ne présente pas les « gagnants » comme un résultat.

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

Le détail est sur le site (l'accueil résume 16 conclusions) et dans les parties « Ce qu'on retient » des notebooks. En gros :

- **Ce qui compte** : la **génération** (la 1re est la plus aimée, c'est l'effet le plus fort du projet), la **position dans la lignée** (la forme finale et la première plaisent, l'étape du milieu beaucoup moins, surtout chez les starters), être **starter**, et être **gros et fort** (les puissants plaisent, pas les petits mignons ; on aime les dragons, moins les insectes et les poissons, comme le trouvait Le Vaillant).
- **Ce qui ne compte presque pas** : le **design** n'explique qu'une toute petite part de l'écart entre générations (plutôt la nostalgie), la **couleur**, le **son du nom**, la **place dans le réseau** de ressemblance.
- **Par pays** : les goûts se ressemblent énormément, avec un grand axe géographique (Amérique latine contre Europe du Nord et Asie de l'Est) ; le favori de chaque pays n'est pas fiable.
- **Le classement** : Dracaufeu en tête des votes, Pikachu des recherches ; le haut est solide, le bas ne l'est pas ; la popularité est très concentrée et le classement stable entre 2019 et 2025.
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

La répartition détaillée est sur [`docs/pipeline.excalidraw`](docs/pipeline.excalidraw) (Luka, Lucas ou les deux). En gros :

- **Luka** : attributs PokéAPI et table maître, couleurs des images (03), noms (04), sur / sous-cotés (05), design ou nostalgie (06), réseau (07), squelette du dashboard et pages correspondantes ;
- **Lucas** : sondages, Google Trends, Wikipedia et événements (collecte), contrôles de qualité, Pokémon of the Year 2020, pays (08), temps (09), biologie (10), classement (11) ;
- **les deux** : la jointure et les contrôles du notebook 01, la relecture croisée et la cohérence entre notebooks et pages.

### Où et comment on a utilisé l'IA (Claude)

On a utilisé Claude à quatre endroits :

1. **Le site.** Tout le code du dashboard Dash (`app/`) : la mise en page, le thème, les graphiques interactifs et le déploiement sur Vercel. Les analyses affichées sur le site sont celles des notebooks : le site ne fait que les montrer. Pourquoi : le dashboard n'était pas le cœur de l'analyse, et on a préféré passer notre temps sur les notebooks. Pour le vérifier, on a contrôlé que chaque page affiche bien les exports des notebooks (`app/data/`), avec les mêmes chiffres.
2. **Les notions hors cours.** Quand une de nos questions demandait une méthode qu'on n'avait pas vue en TP, on a demandé à Claude quelles méthodes existaient pour y répondre et pourquoi, puis on les a appliquées nous-mêmes dans les notebooks, et vérifiées (tests de robustesse, cas regardés à la main). Ça concerne toutes les notions marquées **[hors cours]** dans ce rapport (et « aidé avec Claude » dans le journal [`docs/analyses.excalidraw`](docs/analyses.excalidraw)) :
   - **02** : l'intervalle de confiance de Wilson ;
   - **03** : l'espace Lab et la distance ΔE, les seuils HSV, l'ouverture morphologique ;
   - **04** : la transcription phonétique avec espeak-ng, le test du signe, Mann-Whitney, la correction de Holm ;
   - **05** : la régression linéaire et logistique, les résidus, les erreurs robustes HC3, le R² ajusté ;
   - **06** : Kruskal-Wallis, les régressions emboîtées ;
   - **07** : Kruskal-Wallis, les tests par permutation, la correction de Holm ;
   - **09** : Mann-Whitney, le test placebo, les tests par permutation ;
   - **10** : le test exact de Fisher et la correction de Holm, l'AFC, la loi d'échelle en log, les régressions avec erreurs robustes, la comparaison à des nuages sans groupes ;
   - **11** : le tirage multinomial (sondage rejoué), la courbe de Lorenz et l'indice de Gini.

   Pour les méthodes vues en TP (TP1 à TP4), on ne s'est pas servi de Claude.
3. **La relecture de ce README.** Il a été repris avec Claude à partir de nos notebooks : il a vérifié l'intégrité de nos résultats et méthodes par rapport à ce qu'on y avait déjà écrit (dans les cellules « Ce qu'on a fait et pourquoi »).
4. **La vérification finale.** Avant le rendu, on a fait avec Claude une passe complète pour vérifier l'intégrité de nos résultats : relancer les 11 notebooks dans l'ordre et vérifier que les données du site se reproduisent (à l'arrondi près), puis comparer chaque chiffre et chaque affirmation des textes aux sorties des notebooks. Elle a corrigé une quarantaine d'imprécisions (chiffres mal recopiés, listes incomplètes, formulations trop fortes), sans changer aucune conclusion.

L'idée, c'était de nous challenger : on voulait répondre à des questions qui demandaient plus que ce qu'on avait vu en cours, et Claude nous a servi à trouver les bons outils, qu'on a ensuite appris à utiliser.

**Le site :** https://projet-pokemon-gules.vercel.app/

**Le code source :** https://github.com/Kez0X/projet_pokemon
