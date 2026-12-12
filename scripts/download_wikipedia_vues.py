"""Vues journalières des pages Wikipedia anglaises de chaque Pokémon (juillet 2015 → dernier mois complet).

Sources :
- API MediaWiki (https://en.wikipedia.org/w/api.php) pour trouver le bon titre de chaque Pokémon ;
- API Pageviews de Wikimedia (https://wikimedia.org/api/rest_v1/metrics/pageviews/) pour les vues.

1. Le titre. La plupart des Pokémon n'ont pas d'article à eux : leur nom est une redirection vers une liste
   (« Bulbasaur » → « List of generation I Pokémon »). Les vues d'une redirection sont comptées à part : ce sont
   les gens qui arrivent par ce nom-là. Mais certains noms anglais sont aussi des mots (« Persian », « Onix »…) :
   le nom seul mène alors à autre chose. On compare donc « Nom » et « Nom (Pokémon) » : si les deux mènent à la
   même page, on garde « Nom » (c'est celui que les gens tapent, il porte presque tout le trafic) ; sinon on
   prend « Nom (Pokémon) ». Beaucoup de Pokémon n'ont pas de « Nom (Pokémon) » : on garde alors « Nom » s'il mène
   à une page sur les Pokémon (une liste « List of generation … Pokémon », ou une page dont la courte description
   Wikipedia parle de Pokémon), pour ne pas prendre une entreprise ou un mot qui porte le même nom.
2. Les vues. Une requête par Pokémon, agent « user » (les robots déclarés sont exclus), une requête par seconde
   avec un User-Agent qui identifie le script : sans lui, l'API répond 429 (« trop de requêtes »), c'est ce qui
   avait bloqué la collecte du 17/11. Chaque Pokémon est enregistré dans un fichier à part : on peut relancer le
   script, il reprend où il s'est arrêté.

3. Les 9 pages « List of generation … Pokémon », vers lesquelles pointent la plupart des redirections : elles
   servent de contrôle (si beaucoup de redirections montent ensemble mais pas les listes, ce n'est sans doute pas
   un intérêt humain).

Les fichiers finaux (titres.csv, vues_journalieres.csv.gz, vues_listes.csv) sont versionnés : une nouvelle collecte
peut donner des chiffres un peu différents (Wikimedia corrige parfois ses comptages), et elle prend environ une heure.

Sorties : data/raw/wikipedia/titres.csv, data/raw/wikipedia/vues/<dex>.csv,
          data/raw/wikipedia/vues_journalieres.csv.gz (dex, date, vues),
          data/raw/wikipedia/vues_listes.csv (date, generation, vues)
"""
import time
from pathlib import Path

import pandas as pd
import requests

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "data" / "raw" / "wikipedia"
API = "https://en.wikipedia.org/w/api.php"
VUES = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
        "{titre}/daily/{debut}/{fin}")
DEBUT = "20150701"   # début des données de l'API Pageviews
FIN = "20261130"     # date de fin fixe, pour que deux collectes donnent la même période
UA = {"User-Agent": "projet-pokemon-etudiant/1.0 (analyse de donnees universitaire; python-requests)"}
PAUSE = 1.0


def get(url, **kw):
    """GET poli : en cas de refus (429), on attend le délai demandé par le serveur (ou de plus en plus longtemps)."""
    for essai in range(8):
        r = requests.get(url, headers=UA, timeout=60, **kw)
        if r.status_code != 429:
            return r
        attente = int(r.headers.get("Retry-After", 0)) or 30 * (essai + 1)
        print(f"  refusé (429), on attend {attente} s", flush=True)
        time.sleep(attente)
    raise RuntimeError(f"toujours refusé après 8 essais : {url}")


def resoudre(titres):
    """Titre → page d'arrivée (après redirection), ou None si la page n'existe pas. Par lots de 50."""
    cible = {}
    for i in range(0, len(titres), 50):
        lot = titres[i:i + 50]
        r = get(API, params={"action": "query", "titles": "|".join(lot), "redirects": 1, "format": "json",
                             "formatversion": 2, "maxlag": 5})
        r.raise_for_status()
        q = r.json()["query"]
        norm = {n["from"]: n["to"] for n in q.get("normalized", [])}
        redir = {d["from"]: d["to"] for d in q.get("redirects", [])}
        absentes = {p["title"] for p in q["pages"] if p.get("missing") or p.get("invalid")}
        for t in lot:
            t2 = norm.get(t, t)
            arrivee = redir.get(t2, t2)
            cible[t] = None if (t2 in absentes or arrivee in absentes) else arrivee
        time.sleep(3 * PAUSE)
    return cible


def descriptions(titres):
    """Courte description Wikipedia de chaque page (par exemple « Pokémon species »), par lots de 50."""
    desc = {}
    for i in range(0, len(titres), 50):
        r = get(API, params={"action": "query", "titles": "|".join(titres[i:i + 50]), "prop": "description",
                             "format": "json", "formatversion": 2, "maxlag": 5})
        r.raise_for_status()
        for p in r.json()["query"]["pages"]:
            desc[p["title"]] = p.get("description", "")
        time.sleep(3 * PAUSE)
    return desc


def titres_pokemon():
    noms = pd.read_csv(RACINE / "data/raw/pokeapi/pokemon_species_names.csv")
    en = noms[noms.local_language_id == 9].set_index("pokemon_species_id")["name"]
    en = en.str.replace("’", "'", regex=False)   # Farfetch’d → Farfetch'd, comme sur Wikipedia
    seuls = resoudre(list(en))
    avec = resoudre([f"{n} (Pokémon)" for n in en])
    a_verifier = sorted({c for n, c in seuls.items() if c and avec.get(f"{n} (Pokémon)") is None and "Pokémon" not in c})
    desc = descriptions(a_verifier)
    lignes = []
    for dex, n in en.items():
        c_seul, c_avec = seuls.get(n), avec.get(f"{n} (Pokémon)")
        if c_seul is not None and c_seul == c_avec:
            titre, cible = n, c_seul
        elif c_avec is not None:
            titre, cible = f"{n} (Pokémon)", c_avec
        elif c_seul is not None and ("Pokémon" in c_seul or "Pokémon" in desc.get(c_seul, "")):
            titre, cible = n, c_seul
        else:
            titre, cible = None, None
        lignes.append({"dex": dex, "nom_en": n, "titre": titre, "page_arrivee": cible,
                       "article_propre": titre is not None and cible == titre})
    return pd.DataFrame(lignes)


def vues(titre, fin):
    url = VUES.format(titre=requests.utils.quote(titre.replace(" ", "_"), safe=""), debut=DEBUT, fin=fin)
    r = get(url)
    if r.status_code == 404:   # aucune vue enregistrée pour ce titre
        return pd.DataFrame(columns=["date", "vues"])
    r.raise_for_status()
    it = r.json()["items"]
    return pd.DataFrame({"date": [pd.to_datetime(i["timestamp"][:8]) for i in it], "vues": [i["views"] for i in it]})


def telecharger_listes(fin):
    """Vues des 9 pages « List of generation … Pokémon »."""
    lignes = []
    for g, romain in enumerate(["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"], 1):
        lignes.append(vues(f"List of generation {romain} Pokémon", fin).assign(generation=g))
        time.sleep(PAUSE)
    pd.concat(lignes)[["date", "generation", "vues"]].to_csv(SORTIE / "vues_listes.csv", index=False)
    print("listes des générations → vues_listes.csv")


def main():
    (SORTIE / "vues").mkdir(parents=True, exist_ok=True)
    f_titres = SORTIE / "titres.csv"
    if not f_titres.exists():
        titres_pokemon().to_csv(f_titres, index=False)
    titres = pd.read_csv(f_titres)
    print(f"titres trouvés : {titres.titre.notna().sum()} / {len(titres)} "
          f"(dont {titres.article_propre.sum()} articles propres) ; sans titre : {list(titres[titres.titre.isna()].nom_en)}")

    fin = FIN
    a_faire = [r for r in titres.dropna(subset=["titre"]).itertuples() if not (SORTIE / "vues" / f"{r.dex}.csv").exists()]
    print(f"{len(a_faire)} Pokémon à télécharger (jusqu'au {fin})")
    for k, r in enumerate(a_faire, 1):
        vues(r.titre, fin).to_csv(SORTIE / "vues" / f"{r.dex}.csv", index=False)
        if k % 50 == 0:
            print(f"  {k} / {len(a_faire)}", flush=True)
        time.sleep(PAUSE)

    tout = pd.concat([pd.read_csv(f, parse_dates=["date"]).assign(dex=int(f.stem))
                      for f in sorted((SORTIE / "vues").glob("*.csv"))])
    tout[["dex", "date", "vues"]].sort_values(["dex", "date"]).to_csv(SORTIE / "vues_journalieres.csv.gz", index=False)
    print(f"{tout.dex.nunique()} Pokémon, {len(tout)} lignes → vues_journalieres.csv.gz")
    if not (SORTIE / "vues_listes.csv").exists():
        telecharger_listes(fin)


if __name__ == "__main__":
    main()
