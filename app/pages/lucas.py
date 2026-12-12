"""Pages préparées par Lucas : pour l'instant des cadeaux encore emballés."""
import dash

import theme as t

dash.register_page(
    "classement", path="/classement", name="Classement", order=1,
    layout=lambda: t.cadeau_ferme(
        "Le classement", "Lucas",
        ["Qui est aimé, qui ne l'est pas ? (distributions, top et flop)",
         "Les sondages sont-ils d'accord entre eux ? (Reddit, Pokémon of the Year 2020, Johto Times)",
         "Les effets attendus : génération, stade d'évolution, starter, légendaire, type"],
        "cerfrousse"),
)

dash.register_page(
    "biologie", path="/biologie", name="Biologie", order=5,
    layout=lambda: t.cadeau_ferme(
        "Biologie", "Lucas (notebook) et Luka (page)",
        ["Le Feu est-il rouge ? (types × couleurs)",
         "Les petits Pokémon « mignons » sont-ils plus aimés ?",
         "Une typologie des Pokémon (k-means, GMM, DBSCAN, CAH) et la popularité de chaque groupe"],
        "obalie"),
)
