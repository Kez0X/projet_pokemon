"""Notebook 09 : la popularité dans le temps (vues des pages Wikipedia anglaises, 2015 → 2026)."""
from functools import lru_cache

import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

import theme as t
from donnees import PROCESSED, table_maitre

dash.register_page(__name__, path="/temps", name="Dans le temps", order=8)


def _m(nom):
    return pd.read_csv(PROCESSED / f"methode_09_{nom}.csv")


def _p(p):
    return "< 0,001" if p < .001 else "= " + t.fr(p, 3)


@lru_cache
def _mois():
    return pd.read_csv(PROCESSED / "temps_pokemon_mois.csv", index_col="mois", parse_dates=["mois"])


@lru_cache
def _pics():
    return pd.read_csv(PROCESSED / "temps_pics.csv", parse_dates=["jour"])


def _reperes(fig, y_texte=True):
    """Traits verticaux : sorties des jeux principaux, Pokémon GO, film."""
    ev = _m("evenements")
    for r in ev[ev.categorie == "repère"].itertuples():
        fig.add_vline(x=pd.Timestamp(r.date), line_dash="dot", line_color=t.GRIS_FONCE, line_width=1)
        if y_texte:
            fig.add_annotation(x=pd.Timestamp(r.date), y=1, yref="paper", text=r.court,
                               textangle=-90, showarrow=False, xanchor="right", yanchor="top",
                               font=dict(size=10, color=t.ENCRE_2), bgcolor="rgba(255,253,247,.8)")
    return fig


# ---------- 1. La courbe globale ----------
def bloc_global():
    tot = _m("total").assign(semaine=lambda d: pd.to_datetime(d.semaine))
    q = _m("qualite").iloc[0]
    fig = go.Figure([
        go.Scatter(x=tot.semaine, y=tot.articles, name=f"articles propres ({q.articles} Pokémon)", line=dict(color=t.GLACE, width=1.5),
                   hovertemplate="%{x|%d/%m/%Y} : %{y:,.0f} vues par jour<extra>articles</extra>"),
        go.Scatter(x=tot.semaine, y=tot.redirections, name="redirections (tous les autres)", line=dict(color=t.OR, width=1.5),
                   hovertemplate="%{x|%d/%m/%Y} : %{y:,.0f} vues par jour<extra>redirections</extra>"),
    ])
    fig.update_yaxes(type="log", title="vues par jour (moyenne de la semaine, log)")
    fig.update_layout(legend=dict(y=-.12, yanchor="top"))
    _reperes(fig)

    expl = _m("explications").set_index("explication")
    hors = expl.drop(["Pokémon GO (déploiement)", "pic collectif (robot probable)", "aucune explication"], errors="ignore")
    hors = hors.sort_values("observé")
    f_ex = go.Figure([
        go.Bar(y=hors.index, x=hors["au hasard (moyenne)"], orientation="h", name="si les pics tombaient au hasard",
               marker_color=t.GRIS, marker_cornerradius=3),
        go.Bar(y=hors.index, x=hors["observé"], orientation="h", name="observé", marker_color=t.SAPIN, marker_cornerradius=3),
    ])
    f_ex.update_layout(barmode="group", showlegend=True)
    f_ex.update_xaxes(title="nombre de pics (hors Pokémon GO)")
    n_go = int(expl.loc["Pokémon GO (déploiement)", "observé"])
    n_robots = int(expl.loc["pic collectif (robot probable)", "observé"])

    return t.question(
        "Quand parle-t-on le plus des Pokémon ?",
        ["Pendant l'été 2016, de très loin. ", html.Strong("Pokémon GO a multiplié les vues Wikipedia par plus de 10"),
         " en quelques jours. Derrière, on voit les grands jeux (Let's Go, Épée et Bouclier…), le film Détective "
         "Pikachu et les annonces du Pokémon Day, mais à une tout autre échelle."],
        t.graphe(fig, 400),
        methode=t.etapes([
            ("On a récupéré les vues de chaque Pokémon sur Wikipedia",
             "Vues journalières de la page Wikipedia anglaise de chaque Pokémon, de juillet 2015 à novembre 2026 (API de "
             f"Wikimedia). Seuls {q.articles} Pokémon ont leur propre article (Pikachu, Mewtwo…) ; pour les autres, on "
             "compte la redirection à leur nom (« Bulbasaur » → la liste de la 1re génération), donc seulement ceux qui "
             "tapent ce nom exact. Les niveaux ne se comparent pas : on compare chaque Pokémon à lui-même.", "hors"),
            ("On a d'abord exploré, sans hypothèse",
             f"En regardant les courbes, on a trouvé des pics d'un seul jour entourés de rien ({q.pics_robots} jours, sur "
             f"{q.pokemon_robots} Pokémon) : des robots, qu'on a remplacés par la médiane du mois. Et une baisse des "
             "redirections depuis 2020, pour tous les Pokémon à la fois : sans doute la façon dont les moteurs de recherche "
             "envoient vers Wikipedia qui a changé, pas les goûts.", "exploration"),
            ("On a cherché la cause de chaque pic, en se méfiant du hasard",
             [html.P(f"On a repéré automatiquement tous les moments où un Pokémon dépasse 5 fois son niveau habituel, puis "
                     f"cherché un événement dans les 14 jours avant. {n_go} pics tombent pendant le déploiement de Pokémon GO, "
                     f"et {n_robots} sont des pics « collectifs » de 2024 (des dizaines de Pokémon sans lien qui montent "
                     "ensemble, robots probables). Pour les autres, avec 90 événements en 11 ans, beaucoup de pics tombent "
                     "près de l'un d'eux par hasard : on a donc comparé à des dates tirées au hasard. Seuls les jeux "
                     "principaux, les films et (un peu) les Pokémon Presents font mieux que le hasard."),
              t.mini(f_ex, 300, "Pics attribués à chaque type d'événement, comparés au hasard.")],
             ["exploration", "hors"]),
        ], attention="c'est Wikipedia anglais : surtout des lecteurs anglophones, et ça mesure l'attention (ce qu'on lit), "
                     "pas l'affection. Une grande partie des pics reste sans explication."),
    )


# ---------- 2. Pokémon GO ----------
def bloc_go():
    g = _m("go").assign(mois=lambda d: pd.to_datetime(d.mois))
    s = _m("go_test").iloc[0]
    fig = go.Figure([
        go.Scatter(x=g.mois, y=g.generation_1, name=f"1re génération ({int(s.n_g1)} Pokémon)", line=dict(color=t.ROUGE, width=2.5),
                   hovertemplate="%{x|%m/%Y} : ×%{y:.2f}<extra>1re génération</extra>"),
        go.Scatter(x=g.mois, y=g.generations_2_6, name=f"générations 2 à 6 ({int(s.n_autres)})", line=dict(color=t.GLACE, width=2.5),
                   hovertemplate="%{x|%m/%Y} : ×%{y:.2f}<extra>générations 2 à 6</extra>"),
    ])
    fig.add_vline(x=pd.Timestamp("2016-07-06"), line_dash="dot", line_color=t.GRIS_FONCE)
    fig.add_annotation(x=pd.Timestamp("2016-07-06"), y=1, yref="paper", text="sortie de Pokémon GO", showarrow=False,
                       xanchor="left", yanchor="top", font=dict(size=11, color=t.ENCRE_2))
    fig.add_hline(y=1, line_color=t.GRIS_FONCE, line_width=1)
    fig.update_yaxes(type="log", title="vues / niveau d'avant le jeu (médiane, log)")
    fig.update_layout(showlegend=True)
    return t.question(
        "Pokémon GO a-t-il rendu la 1re génération plus populaire pour de bon ?",
        ["Non. En juillet 2016, ", html.Strong(f"la 1re génération est regardée {t.fr(s.pic_g1, 0)} fois plus qu'avant le jeu"),
         f" (×{t.fr(s.pic_autres, 1)} pour les autres générations). Mais l'écart disparaît en six mois, et un an après, "
         "la 1re génération est même un peu en dessous des autres, par rapport à son niveau d'avant."],
        t.graphe(fig, 380),
        methode=t.etapes([
            ("Chaque Pokémon comparé à lui-même",
             "Pour chaque Pokémon qui existait sur Wikipedia avant le jeu, on divise ses vues de chaque mois par sa moyenne "
             "de juillet 2015 à juin 2016. 1 = son niveau d'avant ; 20 = vingt fois plus regardé.", "transfo"),
            ("Un groupe de contrôle",
             "Pokémon GO ne contenait que les 151 Pokémon de la 1re génération. Les générations 2 à 6 servent de contrôle : "
             "elles vivent les mêmes changements de Wikipedia et le même engouement général, mais n'étaient pas dans le jeu.",
             "hors"),
            ("Un test, un an après",
             f"Rapport « juillet 2017 à juin 2018 / avant le jeu » de chaque Pokémon, 1re génération contre les autres "
             f"(Mann-Whitney) : ×{t.fr(s.un_an_g1)} contre ×{t.fr(s.un_an_autres)}, p {_p(s.p)}. Une explication possible : "
             "en 2016, tous les curieux ont lu ces pages, ensuite ils n'ont plus besoin d'y revenir.", "hors"),
        ]),
    )


# ---------- 3. Les jeux ----------
def bloc_jeux():
    j = _m("jeux")
    # le verdict de chaque jeu, d'après le test placebo (et le cas Ultra-Soleil / Ultra-Lune, expliqué dans la méthode)
    fausse_baisse = j["rang-bisérial"] < 0
    net = (j.p_placebo < .05) & ~fausse_baisse
    etiquette = [f"✓ gén. {g}" if n else (f"gén. {g} : pas un effet du jeu" if f else f"gén. {g} : pas concluant")
                 for g, n, f in zip(j["génération"], net, fausse_baisse)]
    fig = go.Figure([
        go.Bar(x=j.jeu, y=(j["évolution autres"] - 1) * 100, name="les autres générations", marker_color=t.GRIS,
               marker_cornerradius=3, hovertemplate="%{x} : %{y:+.0f} %<extra>autres générations</extra>"),
        go.Bar(x=j.jeu, y=(j["évolution génération du jeu"] - 1) * 100, name="la génération reprise par le jeu",
               marker=dict(color=[t.SAPIN if n else (t.GRIS_FONCE if f else "#8fc1a9") for n, f in zip(net, fausse_baisse)],
                           pattern_shape=["" if n else "/" for n in net], cornerradius=3),
               text=etiquette, textposition="outside", textfont=dict(size=11),
               hovertemplate="%{x} : %{y:+.0f} %<extra>génération du jeu</extra>"),
    ])
    fig.update_layout(barmode="group", showlegend=True)
    fig.update_yaxes(title="évolution des vues le mois de la sortie (%)", ticksuffix=" %",
                     range=[min(-30, (j["évolution génération du jeu"].min() - 1) * 100 - 12), 45])
    fig.add_hline(y=0, line_color=t.GRIS_FONCE, line_width=1)
    note = html.P("✓ = la génération du jeu monte plus que les autres, et plus qu'à presque toutes les dates sans jeu "
                  "(test placebo). Hachuré = l'écart existe, mais des écarts de cette taille arrivent aussi sans jeu. "
                  "Pour Ultra-Soleil et Ultra-Lune, la « baisse » est la fin de la campagne d'annonces de l'été 2017 "
                  "(voir la méthode), pas un effet du jeu.", className="note")
    return t.question(
        "Un nouveau jeu fait-il revenir sa génération ?",
        ["Un peu, parfois. Quand un jeu revient sur une ancienne génération, elle gagne autour de 20 % d'attention de "
         "plus que les autres le mois de la sortie, mais ", html.Strong("seul Diamant Étincelant et Perle Scintillante se "
                                                                       "distingue clairement des variations habituelles"),
         ". Pour Let's Go et Légendes Z-A, des écarts de cette taille arrivent aussi sans jeu. Très loin de Pokémon GO."],
        html.Div([t.graphe(fig, 380), note]),
        methode=t.etapes([
            ("Seulement les jeux qui reprennent une génération existante",
             "Pour un jeu qui introduit une nouvelle génération, les pages de ses Pokémon n'existent pas encore avant la "
             "sortie : on ne peut rien comparer. On garde donc 4 jeux.", "hors"),
            ("Avant / après, puis comparaison aux autres générations",
             "Pour chaque Pokémon : vues des 30 jours après la sortie, divisées par celles de 90 à 30 jours avant (pour ne "
             "pas compter l'excitation des dernières annonces). Puis on compare la génération du jeu aux autres.", "hors"),
            ("Un test placebo, parce que le test classique se trompe",
             "Un test de Mann-Whitney trouvait les 4 jeux « significatifs », parfois dans le mauvais sens. En refaisant le "
             "calcul à des dates sans aucun jeu, il trouvait aussi très souvent des écarts : les Pokémon d'une même "
             "génération bougent ensemble (événements Pokémon GO, anime, annonces), ils ne sont pas indépendants. On a donc "
             "fait le même calcul à une centaine de fausses dates, deux ans autour de chaque sortie : une sortie n'a un "
             "effet que si son écart dépasse presque tous ceux des fausses dates (✓ = mieux que 95 % d'entre elles).",
             "hors"),
            ("Le cas Ultra-Soleil et Ultra-Lune",
             "La 7e génération semble baisser à la sortie. Mais d'août à novembre 2017, elle était déjà 30 % au-dessus des "
             "autres, avec la campagne d'annonces du jeu (nouvelles formes, Ultra-Chimères) : la période de référence tombe "
             "en plein dedans, et ce qu'on voit, c'est la fin de cet emballement, pas un effet du jeu.", "hors"),
        ]),
    )


# ---------- 4. Les Community Days ----------
def bloc_cd():
    pr = _m("cd_profil")
    s = _m("cd_test").iloc[0]
    fig = go.Figure([
        go.Scatter(x=pr.jour, y=pr.q75, line=dict(width=0), showlegend=False, hoverinfo="skip"),
        go.Scatter(x=pr.jour, y=pr.q25, fill="tonexty", fillcolor="rgba(192,57,43,.12)", line=dict(width=0),
                   name="la moitié centrale des événements", hoverinfo="skip"),
        go.Scatter(x=pr.jour, y=pr.moyenne, line=dict(color=t.ROUGE, width=2.5), name="moyenne des Community Days",
                   hovertemplate="jour %{x} : ×%{y:.2f}<extra></extra>"),
    ])
    fig.add_vline(x=0, line_dash="dot", line_color=t.GRIS_FONCE)
    fig.add_hline(y=1, line_color=t.GRIS_FONCE, line_width=1)
    fig.update_xaxes(title="jours avant / après le Community Day")
    fig.update_yaxes(title="vues / niveau habituel")
    fig.update_layout(showlegend=True)
    return t.question(
        "Un Community Day de Pokémon GO fait-il parler du Pokémon ?",
        ["Oui, mais très peu de temps. Le jour J et les deux suivants, ", html.Strong(
            f"le Pokémon mis en avant est regardé {t.fr((s.effet - 1) * 100, 0)} % de plus que d'habitude"),
         ", puis tout redevient normal. Un seul Community Day ne se voit pas dans le bruit : il fallait les regrouper."],
        t.graphe(fig, 340),
        methode=t.etapes([
            ("On a aligné tous les Community Days sur leur jour J",
             f"{int(s.n)} Community Days, {int(s.pokemon)} Pokémon. Pour chacun, les vues du Pokémon autour du jour J, "
             "divisées par son niveau de 45 à 15 jours avant. Puis la moyenne sur tous les événements.", "transfo"),
            ("Un test par permutation",
             f"On remplace chaque vraie date par une fausse date pour le même Pokémon, et on recommence 1 000 fois. Au "
             f"hasard, l'effet moyen vaut ×{t.fr(s.hasard)} et ne dépasse ×{t.fr(s.hasard_95)} que dans 5 % des tirages ; le "
             f"vrai vaut ×{t.fr(s.effet)} (p {_p(s.p)}).", "hors"),
        ]),
    )


# ---------- 5. Le Pokémon de ton choix ----------
def bloc_choix():
    tm = table_maitre().set_index("dex")
    dispo = [int(c) for c in _mois().columns]
    options = [{"label": f"{tm.at[d, 'nom_fr']} (n° {d})", "value": d} for d in sorted(dispo, key=lambda d: tm.at[d, "nom_fr"])]
    return t.question(
        "Et ton Pokémon préféré, quand a-t-on parlé de lui ?",
        "Choisis un Pokémon : sa courbe Wikipedia mois par mois, et ses plus gros pics avec ce qu'on a trouvé autour.",
        html.Div(className="deux-colonnes", children=[
            html.Div([
                html.Div(className="controle", style={"maxWidth": "100%"}, children=[
                    html.Label("Pokémon", htmlFor="temps-choix"),
                    dcc.Dropdown(id="temps-choix", options=options, value=190, clearable=False),
                ]),
                dcc.Graph(id="temps-courbe", config=t.GRAPH_CONFIG),
            ]),
            html.Div(id="temps-fiche", className="fiche"),
        ]),
    )


@callback(Output("temps-courbe", "figure"), Output("temps-fiche", "children"), Input("temps-choix", "value"))
def maj(dex):
    tm = table_maitre().set_index("dex")
    serie = _mois()[str(dex)]
    pics = _pics()
    pics = pics[pics.dex == dex].sort_values("rapport", ascending=False)
    fig = go.Figure(go.Scatter(x=serie.index, y=serie.values, line=dict(color=t.GLACE, width=2), fill="tozeroy",
                               fillcolor="rgba(58,120,181,.1)", hovertemplate="%{x|%m/%Y} : %{y:.1f} vues par jour<extra></extra>"))
    for r in pics.head(5).itertuples():
        fig.add_vline(x=r.jour, line_dash="dot", line_color=t.ROUGE, line_width=1)
    fig.update_yaxes(title="vues par jour (moyenne du mois)", rangemode="tozero")
    fig.update_layout(height=320)
    lignes = []
    for r in pics.head(5).itertuples():
        quoi = r.explication if isinstance(r.explication, str) and r.explication else "rien de connu"
        if isinstance(r.evenement, str) and r.evenement:
            quoi += f" : {r.evenement}"
        lignes.append(html.Li([html.Strong(f"{r.jour:%d/%m/%Y}"), f" (×{t.fr(r.rapport, 0)}) — {quoi}"]))
    fiche = [
        t.image(dex, 110),
        html.H3(tm.at[dex, "nom_fr"]),
        html.P(f"{t.fr(serie.mean(), 1)} vues par jour en moyenne", className="note"),
        html.P("Ses plus gros pics (au moins 5 fois son niveau habituel) :", style={"fontWeight": 800, "marginTop": "8px"}),
        html.Ul(lignes) if lignes else html.P("Aucun : sa courbe est trop plate, ou il a trop peu de vues pour qu'on "
                                              "cherche ses pics (moins d'une par jour).", className="note"),
    ]
    return fig, fiche


def layout():
    return html.Div([
        t.entete_page("Dans le temps",
                      "Onze ans de curiosité sur Wikipedia : quand parle-t-on des Pokémon, et qu'est-ce qui les fait revenir ?",
                      "stalgamin"),
        bloc_global(),
        bloc_go(),
        bloc_jeux(),
        bloc_cd(),
        bloc_choix(),
    ])
