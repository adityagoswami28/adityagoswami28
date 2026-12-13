# /// script
# dependencies = ["beautifulsoup4"]
# ///
"""Build profile.html: the GitHub profile's pictures, cut from the website's own built pages.

Every block is copied from itsadityagoswami/built (same CSS, fonts, doodles), then trimmed.
Run: uv run build.py   then: node shoot.mjs   (writes ../assets/*.png, light and dark)
"""
import copy
import re
from pathlib import Path

from bs4 import BeautifulSoup

SITE = Path.home() / "projects/itsadityagoswami/built"
GAME_PIC = Path.home() / "projects/eleven-fifty-nine/gameplay.png"
OUT = Path(__file__).with_name("profile.html")

home = BeautifulSoup((SITE / "index.html").read_text(), "html.parser")
projects = BeautifulSoup((SITE / "projects.html").read_text(), "html.parser")


def frag(html):
    return BeautifulSoup(html, "html.parser")


def panel(pid, inner, width, extra=""):
    return f'<div class="panel" id="{pid}" style="width:{width}px;{extra}">{inner}</div>\n'


panels = []

# 1. hero: the logo + the home page hero, minus its buttons
logo = home.select_one("header.top a.logo")
logo["href"] = "#"
hero = copy.copy(home.select_one("section.hero"))
heads = hero.select(".pagehead li .v")
heads[2].string = "github"
hero.select_one("p.lead").string = (
    "This is the code side of my sketchbook. Rough ideas, real builds, "
    "and honest notes on what worked and what broke."
)
hero.select_one(".cta").decompose()
panels.append(panel("hero", f'<div class="wrap logobar">{logo}</div>{hero}', 1120))

# 2. the "Things I've built" heading, with a GitHub lead line
builds = home.select_one("#builds")
head = copy.copy(builds.select_one(".sechead"))
head.select_one("p.lead").string = (
    "Each one started as something that annoyed me, or a question I wanted answered. "
    "Open one for the build notes."
)
panels.append(panel("h-built", f'<section class="sec"><div class="wrap">{head}</div></section>', 1120))


def card(pid, art, button=None):
    art = copy.copy(art)
    for c in ("c5", "c7", "tilt-r", "tilt-l"):
        if c in art.get("class", []):
            art["class"].remove(c)
    for sub in art.select(".iact .sub"):
        sub.decompose()
    if button:
        b = art.select_one(".iact .ibtn")
        svg = b.find("svg")
        b.clear()
        b.append(button + " ")
        b.append(svg)
    panels.append(panel(pid, f'<div class="cardbox">{art}</div>', 600))


cards = home.select("#builds article.icard")
card("card-bam", cards[0])
card("card-mc", cards[1])
linden = projects.select_one("article.k-demo")
card("card-linden", linden, "Walk through it")

# 11:59: a new card, built from the Linden House card
game = copy.copy(linden)
game.select_one(".itab").string = "Game"
img = game.select_one(".ipic img")
img["src"] = GAME_PIC.as_uri()
img["alt"] = "11:59: a red phone, a desk clock at 11:47 and a telescope at a snowy mountain observatory."
img["width"], img["height"] = "1600", "900"
game.select_one("h3 a").string = "11:59"
game.select_one("h3 + p").string = (
    "A first-person mystery at a mountain observatory. Midnight keeps repeating. "
    "Find out why, and make it past 11:59."
)
inside = game.select_one("p.inside")
inside.clear()
inside.append(frag('<span class="k">Inside</span> <span>a red phone</span> <span>twelve minutes</span> '
                   '<span>a notebook that remembers</span>'))
card("card-game", game, "Play it in your browser")

# 3. section headings in the same style, one marker swipe each
ul = head.select_one("svg.ul")


def heading(pid, before, word, after="", mark="mk-t", lead=""):
    u = copy.copy(ul)
    h = (f'<div class="sechead"><div><h2>{before}<span class="mk {mark}">{word}</span>{after}</h2>{u}</div>'
         + (f'<p class="lead">{lead}</p>' if lead else "<p></p>") + "</div>")
    panels.append(panel(pid, f'<section class="sec"><div class="wrap">{h}</div></section>', 1120))


heading("h-wins", "Wins ", "so far", lead="Real numbers only. I'd rather undersell it.")
heading("h-setup", "How my ", "setup", " works", mark="mk-s",
        lead="One home server, a few agents, and one memory they all share.")

# 4. resources: the torn sage page, the email box swapped for a repo button
skills = copy.copy(home.select_one("#skills"))
skills.select_one(".pg").decompose()
skills.select_one("p.lead").string = (
    "The skills and guides I use every day, with notes on how to bend them to your own setup. "
    "All in one public repo, free to copy."
)
form = skills.select_one("form")
arrow = form.select_one("button svg")
form.replace_with(frag(f'<div class="cta"><span class="btn">Open the resources repo {arrow}</span></div>'))
panels.append(panel("resources", str(skills), 1120))

# 5. about: who keeps this notebook, with the postcard (links sit under the picture in the README)
about = copy.copy(home.select_one("#about"))
about.select_one(".pg").decompose()
about.select_one(".cta").decompose()
about.select_one("a.resume").decompose()
for a in about.select("a"):
    a.name = "span"
    del a["href"]
panels.append(panel("about", str(about), 1120))

# the page: the website's own <head>, so fonts and colors match exactly
head_html = str(home.head)
head_html = head_html.replace("<head>", f'<head><base href="{SITE.as_uri()}/">', 1)
style = """
<style>
  body{margin:0}
  .panel{position:relative;margin:0 0 60px;overflow:hidden}
  .panel .sec{padding-top:36px;padding-bottom:36px;margin:0}
  .panel#hero .sec{padding-top:8px}
  .logobar{padding-top:28px}
  .logobar .logo{display:inline-block}
  .cardbox{padding:40px 34px 44px 26px}
  .cardbox .icard{margin:0;width:auto}
  .panel .hero h1{margin-top:.2em}
  .panel#hero .lead{max-width:30ch}
  .panel .sechead{display:block}
  .panel .sechead .lead{margin-top:14px;max-width:none}
  .panel .sechead p:empty{display:none}
  .panel[id^=h-] .sec{padding-top:24px;padding-bottom:8px}
  .panel#about .cover{padding-bottom:40px}
</style>"""
head_html = head_html.replace("</head>", style + "</head>")
page = f"""<!DOCTYPE html><html lang="en">{head_html}<body>
<div class="sk" data-theme="light">
<main id="main">
{''.join(panels)}
</main></div></body></html>"""
page = re.sub(r'loading="lazy"', "", page)
OUT.write_text(page)
print("wrote", OUT, "panels:", [re.search(r'id="([^"]+)"', p).group(1) for p in panels])
