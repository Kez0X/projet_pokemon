"""Notebook 11 : le classement (les quatre sources, l'incertitude, la concentration, les accords)."""
from functools import lru_cache

import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

import theme as t
from donnees import PROCESSED

dash.register_page(__name__, path="/classement", name="Classement", order=1)


def _m(nom):
    return pd.read_csv(PROCESSED / f"methode_11_{nom}.csv")


@lru_cache
def _cl():
    return pd.read_csv(PROCESSED / "classement.csv", index_col="dex")


def _p(p):
    return "< 0,001" if p < .001 else "= " + t.fr(p, 2)


# ---------- 1. Les sources ----------
def bloc_sources():
    s = _m("sources")
    lignes = [html.Tr([html.Td(html.Strong(r.source)), html.Td(r._2), html.Td(str(r._3)), html.Td(r.générations),
                       html.Td(r._6)]) for r in s.itertuples()]
    tableau = html.Table(className="tableau", children=[
        html.Thead(html.Tr([html.Th(x) for x in ["Source", "Ce qu'elle mesure", "Pokémon", "Générations", "On peut comparer"]])),
        html.Tbody(lignes)])
    return t.question(
        "Comment mesure-t-on la popularité d'un Pokémon ?",
        ["De quatre façons, qui ne disent pas la même chose. Trois sondages mesurent l'", html.Strong("affection"),
         " (des fans votent pour leurs favoris), Google mesure l'", html.Strong("attention"),
         " (ce qu'on cherche). On ne les fusionne pas en un score unique : on les montre côte à côte."],
        tableau,
        methode=t.etapes([
            ("Pourquoi pas un score unique ?",
             "Une moyenne des sources mélangerait l'affection et l'attention, et avantagerait les Pokémon couverts par plus "
             "de sources (les générations 8 et 9 n'ont que deux sources). On montre donc chaque source, et les Pokémon "
             "qui sont en haut de toutes.", "exploration"),
            ("Et Wikipedia ?",
             "Les vues Wikipedia (page « Dans le temps ») ne servent pas à classer : 950 Pokémon n'ont pas d'article à eux, "
             "et la plupart ont 0 vue par jour depuis 2023 ; les 58 qui ont un article sont justement les plus célèbres. "
             "Wikipedia sert à suivre un même Pokémon dans le temps, pas à comparer les Pokémon entre eux.", "exploration"),
        ]),
    )


# ---------- 2. Le classement et son incertitude ----------
def bloc_top():
    cl = _cl()
    top = cl.dropna(subset=["reddit_rang"]).sort_values("reddit_rang").head(15)
    fig = go.Figure(go.Scatter(
        x=top.reddit_rang, y=top.nom_fr, mode="markers", marker=dict(size=11, color=t.ROUGE),
        error_x=dict(type="data", symmetric=False, array=top.reddit_rang_haut - top.reddit_rang,
                     arrayminus=top.reddit_rang - top.reddit_rang_bas, color=t.ROUGE, thickness=1.5),
        customdata=np.c_[top.reddit_votes, top.reddit_rang_bas, top.reddit_rang_haut],
        hovertemplate="<b>%{y}</b> : %{customdata[0]:.0f} votes<br>place %{x}, entre %{customdata[1]:.0f} et "
                      "%{customdata[2]:.0f} si on rejoue le sondage<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="place dans le classement Reddit 2019 (trait = 95 % des sondages rejoués)")

    def podium(col, n=5, asc=False):
        s = cl[col].dropna().sort_values(ascending=asc).head(n)
        return t.galerie(list(s.index), list(cl.loc[s.index, "nom_fr"]), taille=64)

    johto = cl.sort_values("johto_rang_generation").groupby("generation").head(1)
    return t.question(
        "Qui est le Pokémon le plus aimé ?",
        ["Dans les votes, ", html.Strong("Dracaufeu"), " (premier dans 87 % des sondages rejoués, devant Ectoplasma). "
         "Dans les recherches, ", html.Strong("Pikachu"), ", premier dans 62 des 67 pays. Le haut du classement est "
         "solide ; dès la 5e place, l'ordre devient flou, et le bas du classement ne veut presque rien dire."],
        html.Div([
            t.graphe(fig, 460),
            html.Div(className="deux-colonnes", style={"gridTemplateColumns": "1fr 1fr"}, children=[
                html.Div([html.H3("Le top 5 de Reddit 2019 (votes)"), podium("reddit_votes")]),
                html.Div([html.H3("Le top 5 de Google (recherches)"), podium("trends_pct_median")]),
                html.Div([html.H3("Le top 5 de Pokémon of the Year 2020"), podium("poty_votes")]),
                html.Div([html.H3("Les premiers du Johto Times 2025, génération par génération"),
                          t.galerie(list(johto.index), [f"{n} (gén. {g})" for n, g in zip(johto.nom_fr, johto.generation)],
                                    taille=56)]),
            ]),
        ]),
        methode=t.etapes([
            ("On a rejoué le sondage Reddit 2 000 fois",
             "On retire 52 725 votes au hasard selon les proportions observées (tirage multinomial), et on regarde entre "
             "quelles places chaque Pokémon tombe dans 95 % des cas. Dracaufeu est premier 87 fois sur 100 ; Braségali, "
             "Noctali, Lucario, Gardevoir et Évoli peuvent finir n'importe où entre la 5e et la 12e place ; les 12 Pokémon "
             "à 0 ou 1 vote, entre la 712e et la 802e.", "hors"),
            ("Des intervalles plutôt trop optimistes",
             "Le tirage suppose des votes indépendants, alors que le vrai sondage se faisait en plusieurs tours et que les "
             "participants ne sont pas tirés au hasard. La vraie incertitude est plus grande.", "hors"),
            ("Un classement par génération pour le Johto Times",
             "Ses fans votent génération par génération : on ne peut comparer que des Pokémon d'une même génération, d'où "
             "un premier par génération.", "exploration"),
        ]),
    )


# ---------- 3. La concentration ----------
def bloc_concentration():
    lz = _m("lorenz")
    c = _m("concentration").set_index("mesure")
    fig = go.Figure()
    for mesure, nom, coul in [("affection", "affection (votes Reddit)", t.ROUGE), ("attention", "attention (recherches Google)", t.GLACE)]:
        s = lz[lz.mesure == mesure]
        fig.add_trace(go.Scatter(x=s.x * 100, y=s.y * 100, name=nom, line=dict(color=coul, width=3),
                                 hovertemplate="les %{x:.0f} % les moins populaires : %{y:.0f} %<extra>" + nom + "</extra>"))
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], name="si tous avaient la même part", line=dict(color=t.GRIS_FONCE, dash="dot")))
    fig.update_xaxes(title="part des Pokémon, du moins au plus populaire (%)")
    fig.update_yaxes(title="part cumulée des votes ou des recherches (%)")
    fig.update_layout(showlegend=True)
    a, at = c.loc["affection (votes Reddit)"], c.loc["attention (recherches Google)"]
    return t.question(
        "Quelques stars prennent-elles tout ?",
        ["Presque. ", html.Strong(f"Les 10 % de Pokémon les plus aimés reçoivent {t.pct(a['part des 10 % les plus populaires'])} % des votes"),
         f". Les recherches sont un peu moins inégales en tout, mais dominées par une superstar : Pikachu prend à lui seul "
         f"{t.pct(at['part du premier'])} % de toute l'attention, quand Dracaufeu n'a que {t.pct(a['part du premier'], 1)} % des votes."],
        html.Div(className="deux-colonnes", children=[
            t.graphe(fig, 400),
            html.Div(className="tuiles", children=[
                t.tuile(f"{t.pct(a['part des 10 % les plus populaires'])} %", "des votes pour les 10 % les plus aimés"),
                t.tuile(t.fr(a["Gini"]), "indice de Gini des votes (0 = tous pareils, 1 = un seul prend tout)"),
                t.tuile(f"{t.pct(at['part du premier'])} %", "de toutes les recherches pour Pikachu"),
            ]),
        ]),
        methode=t.etapes([
            ("La courbe de Lorenz et l'indice de Gini",
             "Les outils qu'on utilise pour les inégalités de revenus. On range les Pokémon du moins au plus populaire et on "
             "cumule leur part : plus la courbe s'éloigne de la diagonale, plus quelques Pokémon prennent tout.",
             "exploration"),
            ("Les mêmes Pokémon pour comparer",
             "Affection et attention sont comparées sur les mêmes 784 Pokémon (générations 1 à 7, sans les noms "
             "ambigus) : les votes Reddit d'un côté, les recherches Google en nombre de fois Ectoplasma (médiane des 67 "
             "pays) de l'autre.", "exploration"),
        ]),
    )


# ---------- 4. Accords et désaccords ----------
def bloc_accord():
    ac = _m("accord").set_index("Unnamed: 0")
    de = _m("desaccords").set_index("dex")
    f_ac = go.Figure(go.Heatmap(z=ac.values, x=ac.columns, y=ac.index, zmin=0, zmax=1, colorscale="Greens", showscale=False,
                                text=[[t.fr(v) for v in r] for r in ac.values], texttemplate="%{text}",
                                hovertemplate="%{y} / %{x} : %{z:.2f}<extra></extra>"))
    f_ac.update_yaxes(autorange="reversed")
    haut, bas = de.nlargest(8, "ecart"), de.nsmallest(8, "ecart")
    f_de = go.Figure([
        go.Bar(y=haut.pokemon, x=haut.ecart * 100, orientation="h", marker_color=t.GLACE, name="très cherchés, peu aimés",
               hovertemplate="%{y} : %{x:+.0f} points<extra></extra>"),
        go.Bar(y=bas.pokemon, x=bas.ecart * 100, orientation="h", marker_color=t.ROUGE, name="très aimés, peu cherchés",
               hovertemplate="%{y} : %{x:+.0f} points<extra></extra>"),
    ])
    f_de.update_xaxes(title="attention − affection (points de percentile dans la génération)")
    f_de.update_layout(showlegend=True)
    return t.question(
        "Aimer un Pokémon et le chercher, est-ce pareil ?",
        ["Pas vraiment. ", html.Strong("Les deux sondages sont très d'accord entre eux"),
         f" (corrélation de {t.fr(ac.loc['Reddit', 'Johto Times'])}, à six ans d'écart), ", html.Strong("Google beaucoup moins"),
         f" ({t.fr(ac.loc['Reddit', 'Google'])} et {t.fr(ac.loc['Johto Times', 'Google'])}). On cherche beaucoup des légendaires "
         "et des Pokémon dont on parle (Barpau, Meltan) sans forcément les aimer ; on aime des formes intermédiaires de "
         "starters sans les chercher."],
        html.Div(className="deux-colonnes", children=[t.graphe(f_ac, 320), t.graphe(f_de, 420)]),
        methode=t.etapes([
            ("Comparer dans la génération",
             "L'effet génération ne touche pas toutes les sources pareil. En comparant les percentiles dans la génération, "
             "on mesure l'accord sur « qui est aimé parmi ses contemporains ». Corrélation de Spearman (sur les rangs).",
             "exploration"),
            ("Les désaccords",
             "Pour chaque Pokémon des générations 1 à 7 : son percentile Google moins la moyenne de ses deux percentiles de "
             "sondage. Un Pokémon sur neuf a plus de 40 points d'écart.", "exploration"),
        ]),
    )


# ---------- 5. 2019 → 2025 ----------
def bloc_mouvements():
    cl = _cl()
    test = _m("test_wikipedia").iloc[0]
    v = cl.dropna(subset=["reddit_pct_gen", "johto_pct_gen"])
    par_gen = v.groupby("generation").apply(lambda g: g.reddit_pct_gen.corr(g.johto_pct_gen, method="spearman"))
    fig = go.Figure(go.Bar(x=[f"gén. {g}" for g in par_gen.index], y=par_gen.values, marker_color=t.SAPIN, marker_cornerradius=4,
                           text=[t.fr(x) for x in par_gen.values], textposition="outside",
                           hovertemplate="%{x} : %{y:.2f}<extra></extra>"))
    fig.update_yaxes(title="accord Reddit 2019 / Johto Times 2025", range=[0, 1])
    return t.question(
        "Le classement a-t-il bougé entre 2019 et 2025 ?",
        ["Très peu. Dans chaque génération, le classement de 2025 suit celui de 2019 ",
         html.Strong(f"(corrélation de {t.fr(par_gen.min())} à {t.fr(par_gen.max())})"),
         ". Certains Pokémon semblent avoir beaucoup bougé, mais un test sur une source indépendante ne le confirme pas : "
         "on ne peut pas les distinguer du bruit de deux sondages différents."],
        t.graphe(fig, 300),
        methode=t.etapes([
            ("Comparer dans la génération",
             "Le Johto Times ne compare que dans une génération : on peut dire qui a monté dans sa génération, pas si une "
             "génération entière a rattrapé les autres.", "exploration"),
            ("Un test posé à l'avance",
             f"Si un Pokémon a vraiment gagné des places entre 2019 et 2025, son attention sur Wikipedia a dû monter aussi. "
             f"Sur {int(test.n)} Pokémon, le lien entre gain de places et gain d'attention est nul (Spearman "
             f"{t.fr(test.rho)}, p {_p(test.p)}). Les « gagnants » apparents (Zygarde, Larveyette…) ne sont donc pas "
             "présentés comme un résultat.", "hors"),
        ]),
    )


# ---------- 6. La génération ----------
def bloc_generation():
    g = _m("generation")
    fig = go.Figure([
        go.Scatter(x=g.generation, y=g.reddit_pct * 100, mode="lines+markers", name="Reddit 2019", line=dict(color=t.ROUGE, width=3),
                   hovertemplate="génération %{x} : %{y:.0f}<extra>Reddit</extra>"),
        go.Scatter(x=g.generation, y=g.trends_pct_median * 100, mode="lines+markers", name="Google", line=dict(color=t.GLACE, width=3),
                   hovertemplate="génération %{x} : %{y:.0f}<extra>Google</extra>"),
    ])
    fig.add_hline(y=50, line_dash="dot", line_color=t.GRIS_FONCE)
    fig.update_xaxes(title="génération", dtick=1)
    fig.update_yaxes(title="percentile global médian")
    fig.update_layout(showlegend=True)
    g1 = g.set_index("generation")
    return t.question(
        "Qu'est-ce qui fait le plus monter dans le classement ?",
        ["D'abord la génération : un Pokémon de 1re génération est en médiane au ",
         html.Strong(f"{t.pct(g1.loc[1, 'reddit_pct'])}e percentile"), " des votes Reddit, un Pokémon de 5e génération au ",
         f"{t.pct(g1.loc[5, 'reddit_pct'])}e. Les autres effets (stade, starter, légendaire, type) et la question « design ou "
         "nostalgie ? » sont mesurés sur les pages suivantes."],
        t.graphe(fig, 320),
        methode=t.etapes([
            ("Un percentile global ici",
             "Sur cette figure, on compare tous les Pokémon entre eux (percentile global) : c'est ce qui montre l'effet "
             "génération. Partout ailleurs, on compare les Pokémon dans leur génération, pour que cet effet ne cache pas "
             "les autres.", "exploration"),
            ("Pour aller plus loin",
             [dcc.Link("Sur / sous-cotés", href="/sur-sous-cotes"), " mesure la génération avec les autres effets attendus "
              "dans un même modèle ; ", dcc.Link("Design ou nostalgie", href="/conception"),
              " cherche si l'avantage des anciennes générations vient du design ou de la nostalgie."], "hors"),
        ]),
    )


# ---------- 7. Ton Pokémon ----------
def bloc_choix():
    cl = _cl()
    options = [{"label": f"{r.nom_fr} (n° {d})", "value": d} for d, r in cl.sort_values("nom_fr").iterrows()]
    return t.question(
        "Et ton Pokémon préféré, où est-il ?",
        "Choisis un Pokémon : sa place dans chaque source, avec son incertitude quand on peut la mesurer.",
        html.Div(className="deux-colonnes", children=[
            html.Div(className="controle", style={"maxWidth": "100%"}, children=[
                html.Label("Pokémon", htmlFor="classement-choix"),
                dcc.Dropdown(id="classement-choix", options=options, value=94, clearable=False),
            ]),
            html.Div(id="classement-fiche", className="fiche"),
        ]),
    )


CATEGORIES = {"partout": "populaire partout (en haut de toutes ses sources)",
              "quelque part": "populaire quelque part (en haut d'au moins une source)",
              "nulle part": "populaire nulle part (en haut d'aucune source)"}


@callback(Output("classement-fiche", "children"), Input("classement-choix", "value"))
def fiche(dex):
    r = _cl().loc[dex]
    lignes = []
    if pd.notna(r.reddit_rang):
        lignes.append(html.Li([html.Strong("Reddit 2019 : "), f"{int(r.reddit_rang)}e sur 809 ({int(r.reddit_votes)} votes) ; "
                               f"entre {int(r.reddit_rang_bas)}e et {int(r.reddit_rang_haut)}e si on rejoue le sondage"]))
    else:
        lignes.append(html.Li([html.Strong("Reddit 2019 : "), "pas dans le sondage (génération 8 ou 9)"]))
    lignes.append(html.Li([html.Strong("Johto Times 2025 : "), f"{int(r.johto_rang_generation)}e de la génération {int(r.generation)} "
                           f"(percentile {t.pct(r.johto_pct_gen)}, entre {t.pct(r.johto_pct_gen_bas)} et {t.pct(r.johto_pct_gen_haut)})"]))
    if pd.notna(r.poty_rang_generation):
        lignes.append(html.Li([html.Strong("Pokémon of the Year 2020 : "), f"{int(r.poty_rang_generation)}e de sa région"]))
    else:
        lignes.append(html.Li([html.Strong("Pokémon of the Year 2020 : "), "pas dans le top 30 publié de sa région"]))
    if pd.notna(r.trends_pct_median):
        lignes.append(html.Li([html.Strong("Google : "), f"percentile {t.pct(r.trends_pct_median)} ; dans le top 10 de "
                               f"{int(r.google_pays_top10)} pays sur 67"]))
    else:
        lignes.append(html.Li([html.Strong("Google : "), "retiré (son nom anglais est aussi un mot courant)"]))
    return [
        t.image(dex, 110),
        html.H3(r.nom_fr),
        html.P(CATEGORIES.get(r.categorie, ""), className="note"),
        html.Ul(lignes),
    ]


def layout():
    return html.Div([
        t.entete_page("Le classement",
                      "Qui sont les Pokémon les plus aimés, et à quel point peut-on en être sûr ?", "cerfrousse"),
        bloc_sources(),
        bloc_top(),
        bloc_concentration(),
        bloc_accord(),
        bloc_mouvements(),
        bloc_generation(),
        bloc_choix(),
    ])
