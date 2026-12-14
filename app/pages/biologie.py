"""Notebook 10 : la biologie des Pokémon (types et couleurs, loi d'échelle, Le Vaillant 2020, mignon ou puissant, typologie)."""
from functools import lru_cache

import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html
from scipy.stats import chi2_contingency, mannwhitneyu, spearmanr

import theme as t
from donnees import PROCESSED, sur_sous_cotes

dash.register_page(__name__, path="/biologie", name="Biologie", order=5)

SOURCES = {"johto": "Johto Times", "reddit": "Reddit", "trends": "Google"}
COUL_SOURCE = {"reddit": t.ROUGE, "johto": t.OR, "trends": t.GLACE}
# Couleurs officielles du Pokédex (mêmes teintes que le notebook 10)
PALETTE = {"rouge": "#d9534f", "bleu": "#4a90c2", "vert": "#5bb85c", "jaune": "#f2d13c", "blanc": "#e8e8e8",
           "gris": "#a0a0a0", "marron": "#a0785a", "rose": "#f29bc1", "violet": "#9b6bb8", "noir": "#444444"}
FORMES = {"ball": "boule", "squiggle": "serpentin", "fish": "poisson", "arms": "bras", "blob": "blob",
          "upright": "debout", "legs": "pattes", "quadruped": "quadrupède", "wings": "ailes", "tentacles": "tentacules",
          "heads": "plusieurs têtes", "humanoid": "humanoïde", "bug-wings": "ailes d'insecte", "armor": "carapace"}


def _m(nom):
    return pd.read_csv(PROCESSED / f"methode_10_{nom}.csv")


def _p(p):
    return "< 0,001" if p < .001 else "= " + t.fr(p, 3)


def _holm(p):
    """Correction de Holm (comme statsmodels.multipletests(method="holm"))."""
    p = np.asarray(p, dtype=float)
    ordre = np.argsort(p)
    corr = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[ordre])
    out = np.empty_like(p)
    out[ordre] = np.minimum(corr, 1)
    return out


@lru_cache
def _bio():
    b = pd.read_csv(PROCESSED / "biologie.csv", index_col="dex")
    return b.join(sur_sous_cotes().set_index("dex")[["resid_reddit", "resid_johto", "resid_trends"]])


def tableau(entetes, lignes):
    return html.Table(className="tableau", children=[
        html.Thead(html.Tr([html.Th(e) for e in entetes])),
        html.Tbody([html.Tr([html.Td(c) for c in ligne]) for ligne in lignes]),
    ])


# ---------- 1. Le Feu est-il rouge ? ----------
def _fig_afc():
    a = _m("afc")
    ty, co = a[a.genre == "type"], a[a.genre == "couleur"]
    fig = go.Figure([
        go.Scatter(x=ty.axe1, y=ty.axe2, mode="markers+text", text=ty.nom, textposition="top right", name="types",
                   marker=dict(symbol="square", size=8, color=t.ENCRE_2), textfont=dict(size=11, color=t.ENCRE_2),
                   customdata=ty.n, hovertemplate="<b>%{text}</b> (%{customdata} Pokémon)<extra>type</extra>"),
        go.Scatter(x=co.axe1, y=co.axe2, mode="markers+text", text=co.nom, textposition="bottom center", name="couleurs",
                   marker=dict(size=18, color=[PALETTE[c] for c in co.nom], line=dict(color=t.ENCRE, width=1)),
                   textfont=dict(size=12, color=t.ENCRE), customdata=co.n,
                   hovertemplate="<b>%{text}</b> (%{customdata} Pokémon)<extra>couleur</extra>"),
    ])
    fig.add_hline(y=0, line_color=t.GRIS, line_width=1)
    fig.add_vline(x=0, line_color=t.GRIS, line_width=1)
    fig.update_xaxes(title=f"axe 1 ({t.pct(a.inertie1.iloc[0])} % de l'inertie) : Feu et rouge ← → Plante et vert",
                     zeroline=False, range=[a.axe1.min() - .15, a.axe1.max() + .3])
    fig.update_yaxes(title=f"axe 2 ({t.pct(a.inertie2.iloc[0])} %) : vert, rouge, jaune ↓ ↑ couleurs froides",
                     zeroline=False)
    fig.update_layout(showlegend=False)
    return fig


def bloc_couleurs():
    b = _bio()
    cp = _m("couples")
    off = cp[cp.couleur == "officielle"].set_index("couple")
    fi = _m("types_couleurs_fisher")
    sig = fi[fi.p_holm < .05]
    sans = sorted(set(fi.type) - set(sig.type))

    def couple(c):
        r = off.loc[c]
        return f"{t.pct(r['part dans le type'])} %", f"{t.pct(r['part chez les autres'])} %"

    tab_cp = tableau(
        ["couple posé à l'avance", "couleur", "part dans le type", "chez les autres types", "rapport", "p (Holm)"],
        [[r.couple, r.couleur, f"{t.pct(r[3])} %", f"{t.pct(r[4])} %", f"×{t.fr(r.rapport, 1)}", _p(r.p_holm)]
         for r in cp.itertuples()])

    attitrees = (sig.sort_values("rapport", ascending=False).groupby("type")
                 .apply(lambda g: ", ".join(f"{c} (×{t.fr(r, 1)})" for c, r in zip(g.couleur, g.rapport)), include_groups=False))
    tab_att = tableau(["type", "couleur(s) nettement plus fréquente(s), après Holm"],
                      [[ty, attitrees.get(ty, "aucune")] for ty in sorted(fi.type.unique(), key=lambda x: (x in sans, x))])

    def cramer(col):
        tab = pd.crosstab(b.type1_fr, b[col])
        chi2 = chi2_contingency(tab)[0]
        return np.sqrt(chi2 / (tab.values.sum() * (min(tab.shape) - 1)))
    v_off, v_img = cramer("couleur_fr"), cramer("couleur_image_fr")

    roche = b[b.type1_fr == "Roche"].couleur_fr.value_counts()
    types = sorted(b.type1_fr.unique())
    feu_r, feu_a = couple("Feu ↔ rouge")
    pl_r, pl_a = couple("Plante ↔ vert")
    return t.question(
        "Le Feu est-il rouge ?",
        ["Oui. ", html.Strong(f"{feu_r} des Pokémon Feu sont rouges"), f", contre {feu_a} des autres types ; {pl_r} des "
         f"Plante sont verts (contre {pl_a}). L'Eau est bleue, l'Électrik jaune, et presque chaque type a sa couleur : "
         f"la Fée rose, le Poison violet, le Spectre et les Ténèbres noirs. Seuls {len(sans)} types n'en ont pas "
         f"({', '.join(sans)})."],
        html.Div(className="deux-colonnes", style={"gridTemplateColumns": "1fr 1fr"}, children=[
            html.Div([
                t.graphe(_fig_afc(), 520),
                html.P("L'AFC place les types (carrés) et les couleurs officielles (ronds) sur un même plan. Un type et une "
                       "couleur qui partent du centre dans la même direction vont souvent ensemble.", className="note"),
            ]),
            html.Div([
                html.Div(className="controle", style={"maxWidth": "100%"}, children=[
                    html.Label("Choisis un type 🔍", htmlFor="bio-type"),
                    dcc.Dropdown(id="bio-type", options=types, value="Feu", clearable=False),
                ]),
                dcc.Graph(id="bio-type-graphe", config=t.GRAPH_CONFIG),
                html.Div(id="bio-type-galerie"),
            ]),
        ]),
        methode=t.etapes([
            ("Une couleur et un type par Pokémon",
             "La couleur officielle vient du Pokédex (PokéAPI) ; la couleur d'image est la famille de couleur qui couvre le "
             "plus de surface sur l'illustration (k-means sur les pixels, page « Design ou nostalgie »). On ne garde que le "
             "type principal : avec les deux types, un Pokémon compterait deux fois et les observations ne seraient plus "
             "indépendantes.", "exploration"),
            ("Le lien global : khi² et V de Cramér",
             f"Le type et la couleur officielle sont nettement liés (V de Cramér = {t.fr(v_off)}). Avec la couleur de "
             f"l'image, le lien est plus faible (V = {t.fr(v_img)}) : la couleur officielle est une étiquette choisie par les "
             "jeux, qui suit le type plus fidèlement que la couleur vraiment dessinée.", "exploration"),
            ("Quatre couples posés avant de regarder",
             [html.P("Feu ↔ rouge, Eau ↔ bleu, Plante ↔ vert, Électrik ↔ jaune. Pour chacun, test exact de Fisher (la part de "
                     "cette couleur dans le type contre chez les autres types), avec la correction de Holm pour les 8 tests "
                     "(4 couples × 2 couleurs). Tous tiennent, avec la couleur officielle comme avec l'image."),
              tab_cp], "hors"),
            ("L'AFC, pour voir tout le tableau d'un coup",
             "L'analyse factorielle des correspondances résume le tableau types × couleurs sur un plan (calculée directement "
             "par décomposition en valeurs singulières). Attention à la lecture : un type est placé à une sorte de moyenne de "
             "ses couleurs. L'Insecte paraît plus près du jaune que l'Électrik, alors que l'Électrik est de loin le plus jaune "
             "(47 %) : l'Insecte mélange du rouge et du jaune, deux couleurs voisines sur le plan, et l'Électrik a aussi du bleu, "
             "du noir et du blanc qui le tirent vers le centre. Pour la force d'un lien, c'est le rapport qui fait foi.",
             "transfo"),
            ("Chaque type a-t-il sa couleur ?",
             [html.P(f"Pour chaque type et chaque couleur, Fisher compare la part de la couleur dans le type à sa part chez les "
                     f"autres types, puis Holm sur les {len(fi)} tests. On compare à la répartition habituelle, pas à des couleurs "
                     f"également réparties : un type peut avoir toutes les couleurs et en préférer une. Le graphique de droite "
                     f"montre ces parts ; les barres pâles ne sont pas significatives après Holm."),
              tab_att], "hors"),
        ], attention=["ce test regarde les couleurs une par une. La Roche a bien des « couleurs de pierre », mais partagées "
                      f"entre le marron ({roche.get('marron', 0)}) et le gris ({roche.get('gris', 0)}) : aucune des deux ne tient "
                      "seule après Holm. Le Pokédex surprend parfois (Racaillou est « marron » alors que son image est grise), et "
                      f"{roche.get('bleu', 0)} Roche sont bleus (les fossiles Amonita, Kranidos…). Le Vol n'a que 9 Pokémon en "
                      "type principal : trop peu pour conclure."]),
    )


@callback(Output("bio-type-graphe", "figure"), Output("bio-type-galerie", "children"), Input("bio-type", "value"))
def maj_type(ty):
    b = _bio()
    fi = _m("types_couleurs_fisher")
    f = fi[fi.type == ty].set_index("couleur")
    dans = b[b.type1_fr == ty].couleur_fr.value_counts(normalize=True).reindex(f.index, fill_value=0)
    autres = b[b.type1_fr != ty].couleur_fr.value_counts(normalize=True).reindex(f.index, fill_value=0)
    ordre = dans.sort_values().index
    sig = f.loc[ordre, "p_holm"] < .05
    fig = go.Figure([
        go.Bar(y=ordre, x=autres[ordre] * 100, orientation="h", name="chez les autres types", marker_color=t.GRIS,
               marker_cornerradius=3, hovertemplate="%{y} : %{x:.0f} % chez les autres types<extra></extra>"),
        go.Bar(y=ordre, x=dans[ordre] * 100, orientation="h", name=f"type {ty}", marker_cornerradius=3, showlegend=False,
               marker=dict(color=[PALETTE[c] for c in ordre], opacity=[1 if s else .4 for s in sig],
                           line=dict(color=t.ENCRE, width=[1.5 if s else .5 for s in sig])),
               text=[f"×{t.fr(r, 1)}" if s else "" for r, s in zip(f.loc[ordre, "rapport"], sig)], textposition="outside",
               textfont=dict(size=13, color=t.ENCRE), cliponaxis=False, constraintext="none",
               customdata=np.stack([f.loc[ordre, "rapport"], f.loc[ordre, "p_holm"]], axis=1),
               hovertemplate="%{y} : %{x:.0f} % du type (×%{customdata[0]:.1f}, p Holm = %{customdata[1]:.3f})<extra></extra>"),
    ])
    fig.update_layout(barmode="group", showlegend=False, height=380, margin=dict(r=40))
    fig.update_xaxes(title="part de chaque couleur officielle (%)", range=[0, max(dans.max(), autres.max()) * 100 * 1.18])

    if sig.any():
        c = f[f.p_holm < .05].rapport.idxmax()
        g = b[(b.type1_fr == ty) & (b.couleur_fr == c)].sort_values("johto", ascending=False).head(5)
        pluriel = c if c in ("marron", "gris") else c + "s"
        titre = f"Des Pokémon {ty} {pluriel}, les plus aimés au Johto Times :"
    else:
        g = b[b.type1_fr == ty].sort_values("johto", ascending=False).head(5)
        titre = f"Pas de couleur attitrée : les Pokémon {ty} les plus aimés, de toutes les couleurs."
    return fig, [html.P(f"En couleur : le type {ty} ; en gris : tous les autres types. Les barres pâles ne sont pas "
                        "significatives après Holm.", className="note"),
                 html.P(titre, className="note"), t.galerie(list(g.index), list(g.nom_fr), list(g.couleur_fr), taille=64)]


# ---------- 2. La loi d'échelle ----------
def bloc_echelle():
    b = _bio()
    al = _m("allometrie").iloc[0]
    lt, lp = np.log10(b.taille_m), np.log10(b.poids_kg)
    xs = np.array([b.taille_m.min(), b.taille_m.max()])
    y_fit = 10 ** (al.ordonnee + al.pente * np.log10(xs))
    y_3 = 10 ** (lp.mean() + 3 * (np.log10(xs) - lt.mean()))
    fig = go.Figure([
        go.Scatter(x=b.taille_m, y=b.poids_kg, mode="markers", name="Pokémon", text=b.nom_fr,
                   marker=dict(size=6, color=t.SAPIN, opacity=.45),
                   hovertemplate="<b>%{text}</b><br>%{x} m · %{y} kg<extra></extra>"),
        go.Scatter(x=xs, y=y_fit, mode="lines", name=f"les Pokémon : pente {t.fr(al.pente)}",
                   line=dict(color=t.ROUGE, width=3)),
        go.Scatter(x=xs, y=y_3, mode="lines", name="les animaux de même forme : pente 3",
                   line=dict(color=t.GRIS_FONCE, width=2, dash="dash")),
    ])
    for nom in ["Cosmovum", "Wailord", "Spectrum", "Éthernatos"]:
        r = b[b.nom_fr == nom]
        if len(r):
            r = r.iloc[0]
            fig.add_annotation(x=np.log10(r.taille_m), y=np.log10(r.poids_kg), text=nom, showarrow=True, arrowhead=0,
                               ax=0, ay=-24, font=dict(size=11, color=t.ENCRE_2))
    fig.update_xaxes(type="log", title="taille (m, échelle log)")
    fig.update_yaxes(type="log", title="poids (kg, échelle log)")
    fig.update_layout(showlegend=True, legend=dict(y=1.1))

    # corpulence par type
    med = b.groupby("type1_fr").corpulence.median().sort_values()
    f_c = go.Figure(go.Bar(x=med.values, y=med.index, orientation="h", marker_color=t.GLACE, marker_cornerradius=3,
                           hovertemplate="%{y} : %{x:.0f} kg/m³<extra></extra>"))
    f_c.add_vline(x=13, line_dash="dot", line_color=t.GRIS_FONCE, annotation_text="un humain (13)")
    f_c.update_xaxes(title="corpulence médiane (poids / taille³)")
    leger = b.nsmallest(4, "corpulence").nom_fr
    lourd = b.nlargest(4, "corpulence").nom_fr

    # l'invraisemblance (écart à la droite) et la popularité
    inv = b.residu_allometrique.abs()
    lignes = []
    for s, nom in SOURCES.items():
        for col, lab in [(s, "popularité"), (f"resid_{s}", "résidu « Sur / sous-cotés »")]:
            ok = b[col].notna()
            rho, p = spearmanr(inv[ok], b.loc[ok, col])
            lignes.append([nom, lab, rho, p])
    holm = _holm([l[3] for l in lignes])
    tab_inv = tableau(["source", "mesure", "rho de Spearman", "p (Holm)"],
                      [[s, m, t.fr(r), _p(h)] for (s, m, r, _), h in zip(lignes, holm)])
    rhos = [l[2] for l in lignes]

    return t.question(
        "Les Pokémon suivent-ils les lois des animaux ?",
        ["Non. Chez les animaux de même forme, deux fois plus grand veut dire huit fois plus lourd (pente 3 en log). Chez les "
         "Pokémon, ", html.Strong(f"la pente n'est que de {t.fr(al.pente)}"),
         " : les petits sont trop lourds, les grands trop légers. Et ces Pokémon « invraisemblables » ne sont ni plus ni moins aimés."],
        [t.graphe(fig, 460),
         html.P("Chaque point est un Pokémon (survole pour son nom). Cosmovum mesure 10 cm pour 999,9 kg ; Wailord 14,5 m "
                "pour 398 kg.", className="note")],
        methode=t.etapes([
            ("La loi d'échelle en log",
             f"Une loi « poids = constante × taille^a » devient une droite en log, de pente a. Régression linéaire de "
             f"log(poids) sur log(taille) : pente {t.fr(al.pente)} (IC 95 % : {t.fr(al.bas)} à {t.fr(al.haut)}), "
             f"R² = {t.fr(al.r2)}. Le test « pente = 3 » est rejeté très nettement. Les créateurs choisissent sans doute des "
             "poids « parlants », sans les calculer à partir de la taille.", "exploration"),
            ("Un indice de corpulence",
             [html.P(f"Poids / taille³ (en kg/m³) : environ 13 pour un humain de 1,75 m et 70 kg. Ce n'est pas une vraie "
                     f"densité (un serpent est long et fin), mais ça repère les « ballons » ({', '.join(leger)}) et les "
                     f"« enclumes » ({', '.join(lourd)}). Par type, c'est cohérent : le Spectre est le plus léger, la Glace "
                     "et la Roche les plus lourdes."),
              t.mini(f_c, 420, "Corpulence médiane de chaque type principal.")], "exploration"),
            ("L'invraisemblance et la popularité",
             [html.P(f"On mesure l'invraisemblance par l'écart à la droite (dans un sens ou dans l'autre), puis Spearman avec "
                     f"la popularité (percentile dans la génération) et avec les résidus de la page « Sur / sous-cotés », "
                     f"correction de Holm sur les 6 tests : rho entre {t.fr(min(rhos))} et {t.fr(max(rhos))}, rien de "
                     "significatif."),
              tab_inv], ["exploration", "hors"]),
        ]),
    )


# ---------- 3. Le Vaillant (2020) ----------
def bloc_le_vaillant():
    lv = _m("le_vaillant")
    hyp = list(dict.fromkeys(lv["hypothèse"]))[::-1]
    fig = go.Figure()
    decal = {"reddit": .22, "johto": 0, "trends": -.22}
    for s, nom in SOURCES.items():
        d = lv[lv.source == s].set_index("hypothèse").loc[hyp]
        y = np.arange(len(hyp)) + decal[s]
        ok = d.p_holm < .05
        fig.add_trace(go.Scatter(
            x=d.effet * 100, y=y, mode="markers", name=nom,
            error_x=dict(type="data", symmetric=False, array=(d.haut - d.effet) * 100, arrayminus=(d.effet - d.bas) * 100,
                         color=COUL_SOURCE[s], thickness=1.5, width=0),
            marker=dict(size=11, color=[COUL_SOURCE[s] if o else "#fffdf7" for o in ok],
                        line=dict(color=COUL_SOURCE[s], width=2)),
            customdata=np.stack([d.index, d.p_holm, d.n], axis=1),
            hovertemplate="%{customdata[0]} : %{x:+.1f} points (p Holm = %{customdata[1]:.3f}, %{customdata[2]} Pokémon)"
                          "<extra>" + nom + "</extra>"))
    sens = lv.drop_duplicates("hypothèse").set_index("hypothèse")["sens attendu"]
    fig.update_yaxes(tickvals=np.arange(len(hyp)), ticktext=[f"{h} ({sens[h]})" for h in hyp], range=[-.6, len(hyp) - .4])
    fig.add_vline(x=0, line_color=t.GRIS_FONCE)
    fig.update_xaxes(title="écart de popularité, en points de percentile (à stade et statut égaux)")
    fig.update_layout(showlegend=True, legend=dict(y=1.08))

    disp = _m("insectes_dispersion")
    tab_disp = tableau(["source", "écart-type Insecte", "écart-type autres", "p (Holm)"],
                       [[SOURCES[r.source], t.fr(r[2], 3), t.fr(r[3], 3), _p(r.p_holm)] for r in disp.itertuples()])
    dr = lv[lv["hypothèse"] == "type Dragon"].effet * 100
    return t.question(
        "On aime les dragons, pas les insectes ?",
        ["Oui. Un article (Le Vaillant, 2020) a étudié le même sondage que notre source Reddit. On a testé ses conclusions "
         "avec nos contrôles et nos trois sources : ", html.Strong(f"un Pokémon Dragon est {t.fr(dr.min(), 0)} à "
                                                                   f"{t.fr(dr.max(), 0)} points au-dessus des autres"),
         ", à stade et statut égaux, partout. Les Insectes et les poissons sont moins aimés. Le reste ne se retrouve pas."],
        [t.graphe(fig, 440),
         html.P("Chaque point est l'écart d'une source, avec son intervalle de confiance à 95 %. Point plein : significatif "
                "après la correction de Holm ; point vide : pas significatif. Entre parenthèses, le sens annoncé par l'article.",
                className="note")],
        methode=t.etapes([
            ("Les hypothèses viennent de l'article, pas de nos données",
             "Le Vaillant a classé chaque Pokémon selon l'animal qui l'a inspiré : dragons et dinosaures en tête, puis "
             "mammifères et humanoïdes ; oiseaux, insectes et surtout poissons en bas ; les insectes « divisent » ; les "
             "Pokémon trop communs des premières routes sont peu aimés. Comme ces hypothèses sont posées avant de regarder "
             "nos données, on évite le piège de « trouver puis tester ».", "hors"),
            ("Des approximations, faute de son classement",
             "On n'a pas son classement par animal (fait à la main d'après Bulbapedia). On le remplace par ce qu'on a : le "
             "type Dragon ou Insecte (premier ou second type), la forme du corps de PokéAPI (humanoïde, ailes, poisson) et "
             "un taux de capture de 190 ou plus pour « commun ». Un Pokémon Dragon n'est pas toujours inspiré d'un dragon : "
             "c'est la limite principale.", "exploration"),
            ("Une régression par source, avec nos contrôles",
             "Percentile dans la génération ~ l'indicateur + stade (en détail) + starter + légendaire + fabuleux, erreurs "
             "robustes (HC3). On ne contrôle pas le type, puisque c'est lui qu'on teste (d'où le percentile plutôt que les "
             "résidus de « Sur / sous-cotés », qui retirent déjà les types). Correction de Holm sur les 18 tests "
             "(6 hypothèses × 3 sources).", ["exploration", "hors"]),
            ("Les insectes divisent-ils ?",
             [html.P("On compare la dispersion des résidus (popularité une fois stade, starter et légendaires retirés) des "
                     "Insectes et des autres : test de Brown-Forsythe (Levene autour de la médiane). Non, leur popularité "
                     "n'est pas plus dispersée."),
              tab_disp], "hors"),
        ], attention="l'humanoïde et l'oiseau ne se retrouvent pas, mais c'est là que l'approximation est la plus fragile : "
                     "la forme « humanoïde » regroupe Lucario, Gardevoir et beaucoup de Pokémon Combat ou Glace, et la forme "
                     "« ailes » mélange petits oiseaux et grands légendaires. On ne peut pas dire si c'est l'article ou notre "
                     "approximation qui se trompe."),
    )


# ---------- 4. Mignons ou puissants ? ----------
def bloc_mignon():
    b = _bio()
    mig = _m("mignon")
    pu = mig[mig.variable == "puissance"].set_index("source")
    mi = mig[mig.variable == "mignon"].set_index("source")
    rho = b[["mignon", "puissance"]].corr().iloc[0, 1]
    tab = tableau(["source", "effet du mignon", "p (Holm)", "effet de la puissance", "p (Holm)"],
                  [[SOURCES[s], f"{mi.at[s, 'effet']:+.1f}".replace(".", ","), _p(mi.at[s, "p_holm"]),
                    f"{pu.at[s, 'effet']:+.1f}".replace(".", ","), _p(pu.at[s, "p_holm"])] for s in SOURCES])
    top_m = b.nlargest(6, "mignon")
    return t.question(
        "Les petits mignons sont-ils plus aimés ?",
        ["Non, ce sont les puissants. À puissance égale, être petit, léger et rond ne change rien dans les sondages. ",
         html.Strong(f"Un écart-type de statistiques en plus, c'est {t.fr(pu.effet.min(), 0)} à {t.fr(pu.effet.max(), 0)} "
                     "points de percentile"), " dans les trois sources."],
        [html.Div(className="controle", style={"maxWidth": "100%"}, children=[
            html.Label("Popularité selon :"),
            dcc.RadioItems(id="bio-mignon-source", value="johto", inline=True, className="radio-noel",
                           options=[{"label": v, "value": k} for k, v in SOURCES.items()]),
        ]),
         dcc.Graph(id="bio-mignon-graphe", config=t.GRAPH_CONFIG),
         html.P("Les Pokémon rangés en dix groupes égaux, du moins au plus mignon (ou puissant), et la popularité moyenne de "
                "chaque groupe. Sans contrôle : les deux courbes se reflètent en partie, puisque les mignons sont presque "
                "toujours faibles.", className="note"),
         html.P("Les plus mignons selon notre indice :", className="note", style={"fontWeight": 800}),
         t.galerie(list(top_m.index), list(top_m.nom_fr), taille=72)],
        methode=t.etapes([
            ("Deux raisons d'aimer un Pokémon",
             "Le Vaillant avance qu'on aime un Pokémon puissant (dragons, dinosaures) ou mignon comme un animal de compagnie. "
             "La page « Design ou nostalgie » a trouvé que « gros et fort » plaît. On teste les deux en même temps.", "hors"),
            ("Un indice de « mignon » défini avant de regarder",
             "La moyenne de quatre composantes centrées-réduites, à poids égaux : petit (−log de la taille), léger (−log du "
             "poids), rond (forme « boule » ou « blob ») et bébé. Si on l'avait construit après avoir vu les résultats, on "
             "aurait pu le régler pour qu'il « marche ». La puissance, c'est le total des statistiques, centré-réduit.",
             "exploration"),
            ("Une régression par source",
             [html.P("Percentile dans la génération ~ mignon + mignon² + puissance + stade + starter + légendaire + fabuleux, "
                     "correction de Holm sur les 9 tests. Le terme mignon² regarde si ce sont les extrêmes qui plaisent : non "
                     "plus. Le petit effet négatif du mignon sur Google ne tient pas après Holm."),
              tab], ["exploration", "hors"]),
        ], attention=f"mignon et puissance sont très liés (corrélation de {t.fr(rho)}) : les petits mignons sont presque toujours "
                     "faibles, donc séparer leurs effets demande beaucoup aux données. Et notre indice ne mesure que la taille "
                     "et la rondeur, pas le côté « animal de compagnie » (Évoli, Pikachu), qu'on ne sait pas mesurer."),
    )


@callback(Output("bio-mignon-graphe", "figure"), Input("bio-mignon-source", "value"))
def maj_mignon(source):
    b = _bio().dropna(subset=[source])
    fig = go.Figure()
    for col, nom, coul in [("puissance", "puissance (total des statistiques)", t.ROUGE), ("mignon", "indice de mignon", t.GLACE)]:
        dec = pd.qcut(b[col].rank(method="first"), 10, labels=range(1, 11))
        m = b.groupby(dec, observed=True)[source].mean() * 100
        fig.add_trace(go.Scatter(x=m.index.astype(int), y=m.values, mode="lines+markers", name=nom,
                                 line=dict(color=coul, width=3), marker=dict(size=8),
                                 hovertemplate="dixième %{x} : %{y:.0f}<extra>" + nom + "</extra>"))
    fig.add_hline(y=50, line_dash="dot", line_color=t.GRIS_FONCE)
    fig.update_xaxes(title="dixième (1 = le moins, 10 = le plus)", dtick=1)
    fig.update_yaxes(title=f"popularité moyenne ({SOURCES[source]}, percentile)")
    fig.update_layout(height=360, showlegend=True)
    return fig


# ---------- 5. Une typologie ----------
def bloc_typologie():
    b = _bio()
    ref = _m("reference_sans_groupes")
    fig = go.Figure()
    for var, nom, coul in [("B : gabarit seul", "taille et poids", t.SAPIN), ("gabarit + statistiques", "taille, poids et statistiques", t.OR)]:
        r = ref[ref.variables == var]
        fig.add_trace(go.Scatter(x=r.k, y=r["nuage sans groupes (meilleur des 30)"], mode="lines", line=dict(width=0),
                                 showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=r.k, y=r["nuage sans groupes (moyenne)"], mode="lines", line=dict(color=coul, dash="dot"),
                                 fill="tonexty", fillcolor="rgba(150,140,120,.18)", name=f"{nom} : nuage sans groupes",
                                 hovertemplate="k = %{x} : %{y:.2f}<extra>nuage sans groupes</extra>"))
        fig.add_trace(go.Scatter(x=r.k, y=r["silhouette des vrais Pokémon"], mode="lines+markers", name=f"{nom} : vrais Pokémon",
                                 line=dict(color=coul, width=3), marker=dict(size=9),
                                 hovertemplate="k = %{x} : %{y:.2f}<extra>vrais Pokémon</extra>"))
    fig.update_xaxes(title="nombre de groupes (k-means)", dtick=1)
    fig.update_yaxes(title="silhouette")
    fig.update_layout(showlegend=True, legend=dict(y=1.15))
    b2 = ref[(ref.variables == "B : gabarit seul") & (ref.k == 2)].iloc[0]

    k = _m("k")
    f_k = go.Figure([
        go.Scatter(x=k.k, y=k.silhouette_kmeans, mode="lines+markers", name="k-means", line=dict(color=t.ROUGE)),
        go.Scatter(x=k.k, y=k.silhouette_cah, mode="lines+markers", name="CAH Ward", line=dict(color=t.GLACE)),
    ])
    f_k.update_xaxes(title="nombre de groupes", dtick=1)
    f_k.update_yaxes(title="silhouette")
    f_k.update_layout(showlegend=True)

    ari = _m("ari").set_index(_m("ari").columns[0])
    noms_m = {"kmeans": "k-means", "cah": "CAH", "gmm": "GMM", "dbscan": "DBSCAN"}
    f_ari = go.Figure(go.Heatmap(z=ari.values, x=[noms_m[c] for c in ari.columns], y=[noms_m[c] for c in ari.index],
                                 colorscale=[[0, "#fffdf7"], [1, t.SAPIN]], zmin=0, zmax=1, showscale=False,
                                 text=[[t.fr(v) for v in l] for l in ari.values], texttemplate="%{text}",
                                 hovertemplate="%{x} / %{y} : ARI = %{z:.2f}<extra></extra>"))
    f_ari.update_yaxes(autorange="reversed")

    gr = _m("groupes")
    noms_g = {0: "petits et faibles", 1: "grands et forts"}
    lignes, ps = [], []
    for s in SOURCES:
        for col in [s, f"resid_{s}"]:
            x = [b.loc[b.groupe_bio == g, col].dropna() for g in (0, 1)]
            ps.append(mannwhitneyu(*x)[1])
            lignes.append([SOURCES[s] + (" (résidus)" if col.startswith("resid") else ""), x[0].mean(), x[1].mean()])
    holm = _holm(ps)
    tab_pop = tableau(["mesure", "petits et faibles", "grands et forts", "p (Holm)"],
                      [[m, t.fr(a), t.fr(c), _p(h)] for (m, a, c), h in zip(lignes, holm)])
    tab_gr = tableau(["groupe", "Pokémon", "taille médiane", "poids médian", "statistiques (moyenne)", "légendaires"],
                     [[noms_g[r.groupe_bio], r.n, f"{t.fr(r.taille_mediane, 1)} m", f"{t.fr(r.poids_median, 1)} kg",
                       f"{r.total_stats:.0f}", f"{t.pct(r.part_legendaires)} %"] for r in gr.itertuples()])

    mo = _m("morpho")
    a_ = mo[mo.variables == "A : gabarit + forme"]
    return t.question(
        "Les Pokémon forment-ils des familles biologiques ?",
        ["Non. Avec la taille, le poids, la forme du corps ou les statistiques, les quatre méthodes de clustering du cours "
         "ne s'accordent pas. Le seul découpage qui ressort, ", html.Strong("« petits » contre « grands »"),
         f", donne une silhouette de {t.fr(b2['silhouette des vrais Pokémon'])}, presque autant qu'un ",
         html.Strong("nuage sans aucun groupe"), f" ({t.fr(b2['nuage sans groupes (moyenne)'])} en moyenne) : c'est un continuum "
         "coupé en deux, pas deux espèces."],
        [t.graphe(fig, 400),
         html.P("Trait plein : la silhouette des vrais Pokémon. Pointillés et zone grise : des Pokémon fictifs tirés d'une seule "
                "loi normale, avec les mêmes moyennes et corrélations (30 tirages, moyenne et meilleur). S'il y avait de vraies "
                "familles, le trait plein serait bien au-dessus.", className="note")],
        methode=t.etapes([
            ("Une description large d'abord",
             "Gabarit (taille et poids en log), les 6 statistiques et la forme du corps, sans les couleurs ni les types (c'est "
             "ce qui distingue cette typologie du réseau des sosies). Chaque bloc est standardisé et divisé par la racine de son "
             "nombre de colonnes, pour peser pareil.", "exploration"),
            ("Les quatre méthodes du cours",
             [html.P("k-means et CAH Ward (nombre de groupes choisi par la silhouette et le coude), mélange gaussien (critère "
                     "BIC) et DBSCAN (rayon choisi sur la courbe des distances au 10e voisin). Les critères ne s'accordent pas : "
                     "la silhouette du k-means préfère 2 groupes, celle de la CAH monte un peu jusqu'à 8, le BIC veut toujours "
                     "plus de groupes, DBSCAN en trouve 5 à 10 selon le rayon. Quand les méthodes ne s'accordent pas, c'est "
                     "souvent qu'il n'y a pas de groupes nets."),
              html.Div(className="deux-colonnes", style={"gridTemplateColumns": "1fr 1fr"}, children=[
                  t.mini(f_k, 240, "Silhouette selon le nombre de groupes."),
                  t.mini(f_ari, 240, "Accord entre les découpages (ARI : 1 = identiques, 0 = rien en commun)."),
              ])], "clustering"),
            ("Ce que trouvent les méthodes",
             [html.P("DBSCAN et la CAH plus fine isolent surtout des îlots de formes rares (ailes d'insecte, pattes, "
                     "tentacules, têtes multiples, serpentin) : codée en 0 ou 1, la forme rend ces Pokémon très différents de "
                     "tous les autres, et le reste forme une seule masse. Le k-means coupe en deux :"),
              tab_gr], "clustering"),
            ("Les grands et forts sont-ils plus aimés ?",
             [html.P("Oui dans les sondages, mais l'écart disparaît sur les résidus de « Sur / sous-cotés » (Mann-Whitney, "
                     "Holm sur 6 tests) : il s'explique entièrement par le stade d'évolution et les légendaires."),
              tab_pop], ["clustering", "hors"]),
            ("Sans les statistiques, puis contre un nuage sans groupes",
             f"Les statistiques ne sont pas de la biologie : ce sont des règles du jeu, qui suivent surtout le stade. On refait "
             f"donc la recherche avec la morphologie seulement. Taille, poids et forme : silhouette de "
             f"{t.fr(a_['silhouette k-means'].min())} à {t.fr(a_['silhouette k-means'].max())}, et le k-means et le mélange "
             f"gaussien ne s'accordent pas (ARI ≤ {t.fr(a_['ARI k-means / GMM'].max())}). Taille et poids seuls : la silhouette "
             "paraît bonne, mais un nuage allongé sans aucun groupe, coupé en deux, fait presque aussi bien (graphique du "
             "haut). Le léger excès des vrais Pokémon vient sans doute de valeurs arrondies et de quelques géants.",
             ["clustering", "hors"]),
        ], attention="une silhouette « correcte » ne prouve pas qu'il y a des groupes : il faut la comparer à des données sans "
                     "groupes. Les familles qu'on a en tête (oiseaux, poissons, chenilles) existent bien, mais elles se lisent "
                     "dans la forme du corps et les types, pas dans une structure que le clustering ferait apparaître."),
    )


# ---------- La couleur préférée ----------
def bloc_couleur_preferee():
    moy = _m("couleur_preferee_moyennes").set_index("couleur_fr")
    tests = _m("couleur_preferee")
    ordre = moy[list(SOURCES)].mean(axis=1).sort_values().index

    def figure(prefixe, titre, ref):
        fig = go.Figure()
        for src, nom in SOURCES.items():
            col = prefixe + src
            fig.add_trace(go.Scatter(x=moy.loc[ordre, col] * 100, y=ordre, mode="markers", name=nom,
                                     marker=dict(size=11, color=COUL_SOURCE[src], line=dict(color=t.ENCRE, width=.5)),
                                     hovertemplate="%{y} : %{x:.0f}<extra>" + nom + "</extra>"))
        fig.add_vline(x=ref, line_dash="dot", line_color=t.GRIS_FONCE)
        fig.update_xaxes(title=titre)
        fig.update_layout(showlegend=True)
        return fig

    brut = tests[(tests.couleur == "officielle") & (tests.mesure == "popularité")]
    resid = tests[tests.mesure != "popularité"]
    johto = brut[brut.source == "johto"].iloc[0]
    return t.question(
        "Y a-t-il une couleur préférée ?",
        ["Non. Le jaune et le noir sont un peu devant, le rose, le marron et le gris un peu derrière, mais ",
         html.Strong("les écarts disparaissent une fois le type pris en compte"),
         " : la petite avance du jaune et du noir passe par l'Électrik, les Ténèbres et les légendaires sombres, le retard "
         "du rose par la Fée et les bébés."],
        html.Div(className="deux-colonnes", style={"gridTemplateColumns": "1fr 1fr"}, children=[
            t.mini(figure("", "popularité moyenne (percentile dans la génération)", 50), 360,
                   "Selon la couleur officielle, pour chaque source."),
            t.mini(figure("resid_", "écart à la popularité prévue (type, stade, starter… retirés)", 0), 360,
                   "Les mêmes, une fois retirés les effets attendus du notebook 05 (type compris)."),
        ]),
        methode=t.etapes([
            ("Comparer les couleurs dans la génération",
             f"Kruskal-Wallis sur le percentile dans la génération, pour les trois sources et pour la couleur officielle et "
             f"celle de l'image (6 tests, correction de Holm). Un seul passe la correction : le Johto Times avec la couleur "
             f"officielle (p {_p(johto.p_holm)}). Les écarts restent petits, au plus 10 points de percentile.",
             "exploration"),
            ("Retirer le type",
             f"La couleur suit beaucoup le type (le Feu est rouge) : un « rouge aimé » pourrait n'être qu'un « Feu aimé ». "
             f"Sur les résidus du notebook 05 (génération, stade, starter, légendaire et types retirés), plus aucun écart "
             f"n'est significatif (le plus petit p corrigé vaut {t.fr(resid.p_holm.min())}). Ça rejoint la page « Design ou "
             "nostalgie » : la couleur ne compte presque pas.", "hors"),
        ]),
    )


def layout():
    return html.Div([
        t.entete_page("Biologie",
                      "Les Pokémon sont inspirés d'animaux et de plantes. Leurs couleurs, leur corps et leur force "
                      "disent-ils quelque chose de leur popularité ?", "obalie"),
        bloc_couleurs(),
        bloc_couleur_preferee(),
        bloc_le_vaillant(),
        bloc_mignon(),
        bloc_echelle(),
        bloc_typologie(),
    ])
