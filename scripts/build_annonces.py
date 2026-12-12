"""Événements qui manquaient à data/raw/evenements : annonces, contenus additionnels, jeux mobiles et dérivés.

Pourquoi : l'exploration des vues Wikipedia (notebook 09) montre beaucoup de pics sans événement connu. Les sorties
des jeux principaux et des films ne suffisent pas : il manque les annonces (les « Pokémon Presents »), les contenus
additionnels (DLC) et les jeux mobiles.

Source : Wikipedia anglais, relevé à la main le 12/12/2026. Chaque date est recopiée d'une phrase d'un article,
gardée dans la colonne « phrase » pour pouvoir vérifier.
- Pokémon Presents : on a cherché « Pokémon Presents » dans tout Wikipedia anglais (API de recherche) et gardé les
  dates données explicitement pour une présentation. Bulbapedia, qui en a la liste complète, refuse les requêtes
  automatiques : la liste est donc incomplète (par exemple, la présentation d'août 2023 n'a pas de date précise).
- Contenus additionnels et jeux mobiles : la date de sortie donnée dans l'article du jeu.
- Pokémon GO : la sortie s'est étalée sur plusieurs semaines selon les pays (6 juillet 2016 aux États-Unis, en
  Australie et en Nouvelle-Zélande, 3 août au Brésil…) : on note le début et la fin du déploiement principal.
Ces données sont relevées à la main : elles sont versionnées (data/raw/annonces/).
"""
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "data" / "raw" / "annonces"

# (date, type, titre, article Wikipedia, phrase de l'article)
ANNONCES = [
    ("2020-06-17", "presentation", "Pokémon Presents (juin 2020)", "Pokémon Café ReMix",
     "The game was announced during the Pokémon Presents presentation on June 17, 2020"),
    ("2020-06-24", "presentation", "Pokémon Presents (Pokémon Unite)", "Pokémon Unite",
     "It was announced in a Pokémon Presents presentation on 24 June 2020"),
    ("2021-02-26", "presentation", "Pokémon Presents (25e anniversaire)", "Pokémon Diamond and Pearl",
     "Both games were initially revealed in a Pokémon Presents presentation on February 26, 2021"),
    ("2021-08-18", "presentation", "Pokémon Presents (août 2021)", "Pokémon Brilliant Diamond and Shining Pearl",
     "A Pokémon Presents presentation on 18 August 2021 showed new features"),
    ("2022-02-27", "presentation", "Pokémon Presents (Écarlate et Violet annoncés)", "Pokémon Scarlet and Violet",
     "Pokémon Scarlet and Violet were announced as part of a Pokémon Presents presentation on February 27, 2022"),
    ("2022-08-03", "presentation", "Pokémon Presents (août 2022)", "Pokémon Scarlet and Violet",
     "On August 3, 2022, a third trailer was released alongside an overview trailer during a Pokémon Presents"),
    ("2023-02-27", "presentation", "Pokémon Presents (février 2023)", "The Hidden Treasure of Area Zero",
     "The Hidden Treasure of Area Zero was announced during a Pokémon Presents on 27 February 2023"),
    ("2024-02-27", "presentation", "Pokémon Presents (février 2024)", "Pokémon Trading Card Game Pocket",
     "The game was revealed on February 27, 2024 during a Pokémon Presents presentation"),
    ("2025-02-27", "presentation", "Pokémon Presents (février 2025)", "Pokémon Champions",
     "It was announced on February 27, 2025, during a Pokémon Presents livestream, alongside the gameplay reveal of Pokémon Legends: Z-A"),
    ("2025-07-22", "presentation", "Pokémon Presents (juillet 2025)", "Pokémon Friends",
     "Pokémon Friends was first revealed on July 22, 2025 during a Pokémon Presents presentation"),
    ("2025-09-12", "presentation", "Annonce de Mega Dimension", "Pokémon Legends: Z-A",
     "Pokémon Legends: Z-A – Mega Dimension, was announced on September 12, 2025"),
    ("2026-02-27", "presentation", "Pokémon Presents (30e anniversaire)", "Pokémon Winds and Waves",
     "Winds and Waves were revealed officially in a Pokémon Presents event on February 27, 2026"),
    ("2020-06-17", "dlc", "The Isle of Armor (Épée et Bouclier)", "Pokémon Sword and Shield Expansion Pass",
     "The Isle of Armor was released worldwide on June 17, 2020"),
    ("2020-10-23", "dlc", "The Crown Tundra (Épée et Bouclier)", "Pokémon Sword and Shield Expansion Pass",
     "The Crown Tundra, which was released on October 23, 2020"),
    ("2023-09-13", "dlc", "The Teal Mask (Écarlate et Violet)", "The Hidden Treasure of Area Zero",
     "The first part, The Teal Mask, was released on September 13, 2023"),
    ("2023-12-14", "dlc", "The Indigo Disk (Écarlate et Violet)", "The Hidden Treasure of Area Zero",
     "the second part, The Indigo Disk, was released on December 14, 2023"),
    ("2024-01-11", "dlc", "Épilogue (Écarlate et Violet)", "The Hidden Treasure of Area Zero",
     "January 11, 2024 (Epilogue)"),
    ("2025-12-10", "dlc", "Mega Dimension (Légendes Z-A)", "Pokémon Legends: Z-A",
     "The DLC was released on December 10, 2025"),
    ("2016-03-18", "jeu", "Pokkén Tournament (Wii U)", "Pokkén Tournament", "Wii U: March 18, 2016"),
    ("2018-01-31", "dlc", "Pokkén Tournament DX, Pack One", "Pokkén Tournament",
     "In Pack One, Aegislash is a fighter along with Mega Rayquaza and Mimikyu as support Pokémon, which was released on January 31, 2018"),
    ("2018-03-23", "dlc", "Pokkén Tournament DX, Pack Two", "Pokkén Tournament",
     "In Pack Two, Blastoise is a fighter along with Mew and Celebi as support Pokémon, which was released on March 23, 2018"),
    ("2019-08-29", "jeu", "Pokémon Masters", "Pokémon Masters EX",
     "The game was released worldwide on August 29, 2019, for iOS and Android phones"),
    ("2021-09-22", "jeu", "Pokémon Unite (mobile)", "Pokémon Unite",
     "for Android and iOS in 73 countries on 22 September 2021"),
    ("2023-07-17", "jeu", "Pokémon Sleep", "Pokémon Sleep",
     "The app was first released in Japan, Australia, Canada, New Zealand, and Latin American countries on July 17, 2023"),
    ("2024-09-26", "jeu", "Pokémon TCG Pocket (lancement test)", "Pokémon Trading Card Game Pocket",
     "had a soft-launch in New Zealand on September 26, 2024"),
    ("2024-10-30", "jeu", "Pokémon TCG Pocket", "Pokémon Trading Card Game Pocket",
     "and officially released on October 30, 2024 on both iOS and Android devices"),
    ("2024-12-12", "dlc", "Pokémon TCG Pocket, extension Mythical Island", "Pokémon Trading Card Game Pocket",
     "The game's second expansion, Mythical Island, was released on December 12, 2024"),
    ("2016-08-03", "jeu", "Pokémon GO (Brésil et Amérique latine)", "Pokémon Go",
     "he hoped the app would be released in Brazil before the start of the 2016 Summer Olympics (ultimately it was, on August 3)"),
]


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(ANNONCES, columns=["date", "type", "titre", "source_wikipedia", "phrase"])
    df["date"] = pd.to_datetime(df["date"])
    df.sort_values("date").to_csv(SORTIE / "annonces.csv", index=False)
    print(df.groupby("type").size().to_dict(), "→", SORTIE / "annonces.csv")


if __name__ == "__main__":
    main()
