#!/usr/bin/env python3
"""The player portal: one page per player character, portal/<name>.html, plus portal/index.html to pick one.
Built by pages.py after the codex, from the same vault and the same player rules, so it shows only:
  - lines stamped with a played session (as the codex does), from the character's own note;
  - lines stamped *(backstory)*: backstory the player worked out with Tom. Shown apart, marked not canon.
Never DM callouts, plans, untagged or *(prep)* lines. Links go to the codex.
The portal grows piece by piece toward a full character sheet: the Sheet section reads the character's frontmatter
(hp, slots, conditions, sheet_at, ddb), and new sections add here."""
import html, json, os, re

import pages
from pages import LINK, TAG, sections, links_for, snum

OUT = os.path.join(pages.REPO, "portal")
CODES = os.path.join(OUT, "codes.json")   # SHA-256 of each player's portal code, by page name; the codes themselves live on the Gus relay (tools/osse/portal_codes.py)

# The player lock: a curtain, like the game master lock (assets/dm.js). The page hides until the player's code (or the hub's
# game master passcode, already unlocked in this browser) is entered. The content is still in this public repository.
LOCK_HEAD = ('<style>html:not(.pl-ok) body>*:not(#plock){display:none!important}'
             '#plock{max-width:24rem;margin:18vh auto;padding:1.5rem;border-radius:10px;background:rgba(20,19,24,.85);color:#e9e6e0;font-family:Spectral,serif}'
             '#plock h1{color:#ebe8e1;font-family:Cinzel,serif;font-size:1.4rem;margin:0 0 .4rem}#plock p{margin:.2rem 0 1rem;opacity:.85}'
             '#plock input{font:500 1.2rem "IBM Plex Mono",monospace;letter-spacing:.15em;width:100%;box-sizing:border-box;padding:.6rem;min-height:44px;border-radius:6px;border:1px solid #6f6b7d;background:#08080a;color:#ebe8e1;text-transform:uppercase}'
             '#plock button{margin-top:.7rem;min-height:44px;width:100%;border:0;border-radius:6px;background:#c99a5b;color:#08080a;font:600 1rem Spectral,serif}'
             '#plock .msg{min-height:1.2rem;color:#e7a3a3;margin:.6rem 0 0}</style>'
             '<script>try{var L=localStorage,H=document.currentScript.dataset.h;if(L.getItem("osse-hub-dm")||(H&&L.getItem("osse-portal-"+H.slice(0,12))===H))document.documentElement.classList.add("pl-ok")}catch(e){}</script>')
LOCK_BODY = """<div id="plock" hidden><h1>%s</h1><p>Enter the code your game master gave you.</p>
<form><input id="pl-code" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="20" placeholder="ABCD-EFGH" aria-label="Code">
<button type="submit">Open</button><p class="msg" id="pl-msg"></p></form></div>
<script>(()=>{const root=document.documentElement,box=document.getElementById("plock"),H="%s";if(root.classList.contains("pl-ok"))return;box.hidden=false;
const norm=v=>{const c=v.toUpperCase().replace(/[^A-Z0-9]/g,"");return c.length===8?c.slice(0,4)+"-"+c.slice(4):v.trim().toUpperCase();};
box.querySelector("form").addEventListener("submit",async e=>{e.preventDefault();const v=norm(document.getElementById("pl-code").value);
const d=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(v)))).map(b=>b.toString(16).padStart(2,"0")).join("");
if(d===H){try{localStorage.setItem("osse-portal-"+H.slice(0,12),H)}catch(x){}root.classList.add("pl-ok");box.hidden=true;}
else document.getElementById("pl-msg").textContent="That code was not accepted.";});})();</script>"""


def codes():
    try:
        return json.load(open(CODES, encoding="utf-8"))
    except (OSError, ValueError):
        return {}
BACKSTORY = re.compile(r"\*\(backstory\)\*")

CSS = """
.portal h1{margin-bottom:.2rem}.portal .who{opacity:.8;margin:0 0 1.2rem}
.sheetbox{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:.6rem;margin:0 0 1rem}
.sheetbox div{border:1px solid rgba(111,107,125,.35);border-radius:6px;padding:.55rem .7rem;background:rgba(111,107,125,.08)}
.sheetbox dt{font:500 .72rem/1.3 "IBM Plex Mono",monospace;text-transform:uppercase;letter-spacing:.06em;opacity:.75}
.sheetbox dd{margin:.15rem 0 0;font:600 1.15rem/1.3 "IBM Plex Mono",monospace}
.notcanon{border-left:3px solid #6b50d6;padding:.2rem 0 .2rem .9rem;margin:.4rem 0 1rem}
.notcanon .lede{font-style:italic;opacity:.85;margin:.2rem 0 .6rem}
.items li small{display:block;opacity:.8}
.picker{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.8rem;margin-top:1rem}
.picker a{display:block;border:1px solid rgba(111,107,125,.35);border-radius:8px;padding:1rem;background:rgba(111,107,125,.08);text-decoration:none;min-height:44px}
.picker b{display:block;font-family:Cinzel,serif;font-size:1.2rem}.soon{opacity:.7;font-size:.95rem}
"""


class PortalSite(pages.Site):
    """The codex's player rules, with links pointing into the codex."""
    def a(self, name, text=None):
        h, nid = self.href(name)
        t = html.escape(text or name)
        return f'<a href="../codex/{h}">{t}</a>' if h else f'<span class="nolink">{t}</span>'

    def backstory_lines(self, lines):
        out = []
        for ln in lines:
            if ln.startswith(">"):
                continue
            if re.match(r"\s*[-*] ", ln) and BACKSTORY.search(ln):
                out.append(BACKSTORY.sub("", ln).rstrip())
        return out


def head(title, h=None):
    lock = LOCK_HEAD.replace("document.currentScript.dataset.h", json.dumps(h)) if h else ""
    return (f'<!doctype html><html lang="en-CA"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<meta name="robots" content="noindex"><title>{html.escape(title)} · Player portal</title>'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600&family=Spectral:ital,wght@0,400;0,600;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap">'
            '<link rel="stylesheet" href="../codex/pages.css"><link rel="stylesheet" href="../assets/nav.css">'
            f'<style>{CSS}</style>{lock}</head><body><div class="wrap">')


def topbar(site, here):
    nav = [("hub", "Table hub", "../"), ("chronicle", "Chronicle", "../chronicle/"), ("codex", "Codex", "../codex/"), ("portal", "Player portal", "./")]
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == here else ""}>{l}</a>' for k, l, h in nav)
    return (f'<header><div><div class="eyebrow">Player portal · after S{site.cur}</div></div>'
            f'<nav class="sitenav" aria-label="Site">{links}</nav></header>')


def pcs(site):
    return sorted((n for n in site.g["nodes"] if n["type"] == "pc" and n["id"] in site.keep), key=lambda n: n["id"])


def sheet(fm):
    cells = []
    hp, mx, tmp = fm.get("hp"), fm.get("hp_max"), fm.get("hp_temp")
    if hp not in (None, ""):
        cells.append(("Hit points", f"{hp} / {mx}" + (f" +{tmp}" if tmp not in (None, "", 0, "0") else "")))
    for k, lab in (("slots", "Spell slots"), ("conditions", "Conditions")):
        v = fm.get(k)
        if v not in (None, ""):
            cells.append((lab, str(v)))
    if not cells:
        return ""
    at = fm.get("sheet_at")
    return ('<section><h2>Sheet' + (f' <span>as of the end of {html.escape(str(at))}</span>' if at else "") + "</h2>"
            '<dl class="sheetbox">' + "".join(f"<div><dt>{html.escape(l)}</dt><dd>{html.escape(v)}</dd></div>" for l, v in cells) + "</dl>"
            + (f'<p><a href="{html.escape(str(fm["ddb"]))}" rel="noopener">Full sheet on D&amp;D Beyond</a></p>' if fm.get("ddb") else "")
            + '<p class="soon">More of the sheet (equipment, skills, spells) will come here, a piece at a time.</p></section>')


def items(site, nid):
    rows = []
    for e in site.g["edges"]:
        if e["from"] != nid or e.get("family") != "thing" or e["origin"] != "written" or e.get("layer") != "canon":
            continue
        other = e["to"]
        if other not in site.keep or e.get("type") not in ("holds", "wears", "carries", "owns"):
            continue
        s, en = e.get("start"), e.get("end")
        if (s is not None and s > site.cur) or (en is not None and en <= site.cur):
            continue
        rows.append((other, e))
    if not rows:
        return ""
    li = []
    for other, e in sorted(rows, key=lambda x: -(int(x[1].get("weight") or 0))):
        line = site.first_canon(other)
        note = e.get("note") or ""
        li.append(f"<li>{site.a(other)}" + (f" <small>{site.inline(note)}</small>" if note else "")
                  + (f"<small>{site.inline(line)}</small>" if line else "") + "</li>")
    return f'<section><h2>What you carry</h2><ul class="items plain">{"".join(li)}</ul></section>'


def pc_page(site, n):
    nid = n["id"]
    text = site.text(nid)
    fm = pages.build.frontmatter(text)
    sec = dict(sections(text))
    h = codes().get(site.slugs[nid])
    out = [head(nid, h), topbar(site, "pc"), '<main class="sheet portal">', f"<h1>{html.escape(nid)}</h1>"]
    bits = [str(fm[k]) for k in ("class", "race") if fm.get(k)]
    if bits or fm.get("player"):
        out.append(f'<p class="who">{html.escape(" · ".join(bits))}{" · played by " + html.escape(str(fm["player"])) if fm.get("player") else ""}</p>')
    out.append(sheet(fm))
    now = site.filter_lines(sec.get("Now", []))
    if now:
        out.append(f"<section><h2>Where you stand</h2>{site.blocks(now)}</section>")
    out.append(items(site, nid))
    known = site.filter_lines(sec.get("Who they are", []))
    if known:
        out.append(f"<section><h2>Who you are, as play has shown</h2>{site.blocks(known)}</section>")
    back = site.backstory_lines(sec.get("Who they are", []))
    if back:
        out.append('<section class="notcanon"><h2>Your backstory <span>not canon yet</span></h2>'
                   '<p class="lede">What you and your game master worked out for this character. It becomes canon when it comes out in play.</p>'
                   f"{site.blocks(back)}</section>")
    rows, past, _, _, _ = links_for(site, nid)
    people = [r for r in rows if r[1] in ("kin", "social")]
    if people:
        out.append(f'<section><h2>People in your life</h2>{pages.link_rows(site, people)}</section>')
    log = site.filter_lines(sec.get("Session Log", []))
    if log:
        out.append(f'<section class="log"><h2>Your story so far</h2>{site.blocks(log)}</section>')
    out.append(f'<footer>Only what has come out in play up to S{site.cur}, and your own backstory. '
               f'<a href="../codex/{site.slugs[nid]}.html">Your codex entry</a></footer></main></div>'
               + (LOCK_BODY % (html.escape(nid), h) if h else "") + "</body></html>")
    return "".join(x for x in out if x)


def index(site):
    cards = []
    for n in pcs(site):
        fm = pages.build.frontmatter(site.text(n["id"]))
        cards.append(f'<a href="{site.slugs[n["id"]]}.html"><b>{html.escape(n["id"])}</b>'
                     f'<span>{html.escape(str(fm.get("player", "")))}</span></a>')
    return (head("Choose your character") + topbar(site, "portal") + '<main class="sheet portal"><h1>Player portal</h1>'
            '<p class="who">Your character: where you stand, what you carry, your story so far and your backstory.</p>'
            f'<div class="picker">{"".join(cards)}</div></main></div></body></html>')


def build_portal(g):
    site = PortalSite(g, True)
    os.makedirs(OUT, exist_ok=True)
    keep, changed = {"index.html"}, 0
    changed += pages.write(os.path.join(OUT, "index.html"), index(site))
    for n in pcs(site):
        f = site.slugs[n["id"]] + ".html"; keep.add(f)
        changed += pages.write(os.path.join(OUT, f), pc_page(site, n))
    for f in os.listdir(OUT):
        if f.endswith(".html") and f not in keep:
            os.remove(os.path.join(OUT, f)); changed += 1
    return len(keep) - 1, changed
