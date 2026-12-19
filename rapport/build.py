#!/usr/bin/env python3
"""Génère rapport.pdf à partir du README.md.

Usage (depuis la racine du dépôt) : python3 rapport/build.py
Demande pandoc et google-chrome.
"""
import pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAPPORT = ROOT / "rapport"
GITHUB = "https://github.com/Kez0X/projet_pokemon"
SITE = "https://projet-pokemon-gules.vercel.app/"

src = (ROOT / "README.md").read_text(encoding="utf-8")

# Introduction : entre le titre et le sommaire du README (le sommaire est régénéré)
intro = src[src.index("\n", src.index("# ")) + 1:src.index("## Sommaire")]
intro = re.sub(r"\n---\s*$", "\n", intro.strip())
corps = src[src.index("## 1."):]
corps = re.sub(r"([^\n])\n---\n", r"\1\n\n---\n", corps)

# Liens relatifs du dépôt -> liens GitHub (sinon ils pointent vers des fichiers locaux dans le PDF)
lien_re = re.compile(r"\]\(([^)]*?)\)")
def relier(texte):
    return lien_re.sub(lambda m: m.group(0) if m.group(1).startswith(("http", "#", "mailto:"))
                       else f"]({GITHUB}/blob/main/{m.group(1)})", texte)
intro, corps = relier(intro), relier(corps)

(RAPPORT / "_corps.md").write_text(corps, encoding="utf-8")
(RAPPORT / "_intro.md").write_text(intro, encoding="utf-8")
intro_html = subprocess.run(["pandoc", str(RAPPORT / "_intro.md"), "-f", "gfm", "-t", "html5"],
                            check=True, capture_output=True, text=True).stdout

cover = f"""<section class="cover">
  <img class="logo" src="logo_lyon1.png" alt="Université Claude Bernard Lyon 1">
  <div class="ue">TIW-DAD · Analyse de données (Data Analysis) · M2 TIW</div>
  <h1>Rapport d'analyse de données</h1>
  <p class="subtitle">Qu'est-ce qui rend un Pokémon populaire ?</p>
  <p class="soustitre">Projet de dashboard Dash « Le Pokédex de Noël »</p>
  <div class="rule"></div>
  <table class="group">
    <tr><td>Luka <span class="nom">BAUDRANT</span></td></tr>
    <tr><td>Lucas <span class="nom">PROVOST</span></td></tr>
  </table>
  <div class="liens">
    <div><b>Site :</b> <a href="{SITE}">{SITE.removeprefix('https://').rstrip('/')}</a></div>
    <div><b>Code source :</b> <a href="{GITHUB}">{GITHUB.removeprefix('https://')}</a></div>
  </div>
  <div class="meta">
    <b>Enseignant :</b> Antoine Richard<br>
    <b>Année universitaire :</b> 2026-2027<br>
    Université Claude Bernard Lyon 1
  </div>
</section>
<section class="presentation">
<h2 class="intro">Présentation</h2>
{intro_html}
</section>
"""
(RAPPORT / "_cover.html").write_text(cover, encoding="utf-8")

html_out = RAPPORT / "_rendu.html"
subprocess.run([
    "pandoc", str(RAPPORT / "_corps.md"), "-f", "gfm", "-t", "html5", "-s",
    "--metadata", "pagetitle=Rapport d'analyse de données – Pokémon", "--metadata", "lang=fr",
    "--toc", "--toc-depth=3",
    "--template", str(RAPPORT / "template.html"), "--include-before-body", str(RAPPORT / "_cover.html"),
    "-o", str(html_out),
], check=True)

pdf = ROOT / "rapport.pdf"
subprocess.run([
    "google-chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer",
    "--allow-file-access-from-files", f"--print-to-pdf={pdf}", html_out.as_uri(),
], check=True, stderr=subprocess.DEVNULL)
for f in ("_corps.md", "_intro.md", "_cover.html", "_rendu.html"):
    (RAPPORT / f).unlink()
print(pdf)
