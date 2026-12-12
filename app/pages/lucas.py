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
