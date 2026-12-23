#!/usr/bin/env python3
"""Build the produce portal.

  produce/data.py  ->  produce/<slug>/index.html
                       produce/index.html

Reuses the blog's shell and stylesheet so the whole site outside the animated
home page is one consistent set of pages. Run buildblog.py after this so the
sitemap picks the produce URLs up.
"""
import html, pathlib, sys

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "produce"))
import data as D  # noqa: E402
sys.path.insert(0, str(ROOT))
import sitekit as K  # noqa: E402

SITE = "https://terrafrescatrading.com"
WA_US = ("https://wa.me/19543523599?text=Hi%20Terra%20Fresca%20%E2%80%94%20I%27d%20like%20to"
         "%20talk%20about%20sourcing%20fruit%20from%20Brazil.")


def calendar(peak, available):
    """Twelve cells: solid for the export window, tinted where fruit can be had."""
    cells = ""
    for m in range(1, 13):
        cls = "pk" if m in peak else ("av" if m in available else "")
        cells += (f"<span class='{cls}' title='{D.MONTH_NAMES[m-1]}'>"
                  f"<i>{D.MONTHS[m-1]}</i></span>")
    return (f"<div class='cal'>{cells}</div>"
            "<p class='callegend'><b></b> Export window <b class='b2'></b> Also available</p>")


def shell(title, desc, canonical, body, extra_head=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#021F36">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Terra Fresca Trading">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:image" content="https://terrafrescatrading.com/assets/og-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Terra Fresca Trading logo with a crate of mangoes">
<meta name="twitter:image" content="https://terrafrescatrading.com/assets/og-card.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/blog/blog.css">
<link rel="stylesheet" href="/scripts/languages.css">
<script src="/scripts/languages.js" defer></script>
<script src="/scripts/inquiry.js" defer></script>
{extra_head}
</head>
<body>
<header class="bhead">
  <a class="blogo" href="/"><b>TERRA FRESCA</b><i>Global Produce Trading</i></a>
  <nav><a href="/">Home</a><a href="/produce/">Produce</a><a href="/services/">Services</a><a href="/about/">About</a><a href="/blog/">Blog</a><a href="/contact/">Contact</a></nav>
</header>
{body}
<footer class="bfoot">
  <div class="fgrid">
    <div class="fcol wide">
      <p class="tag">From Brazilian soil.<br>To tables worldwide.</p>
      <p class="sm">Over fifteen years trading Brazilian produce, with more than thirty partner
      farms and retail across Minas Gerais and S&#227;o Paulo.</p>
    </div>
    <div class="fcol">
      <h4>Produce</h4>
      {"".join(f'<a href="/produce/{p["slug"]}/">{html.escape(p["name"])}</a>' for p in D.PRODUCTS[:6])}
      <a href="/produce/">All produce &#8594;</a>
    </div>
    <div class="fcol">
      <h4>Company</h4>
      <a href="/">Home</a><a href="/services/">Services</a><a href="/about/">About</a>
      <a href="/blog/">Blog</a><a href="/contact/">Contact</a>
    </div>
    <div class="fcol">
      <h4>Contact</h4>
      <a href="mailto:trade@terrafrescatrading.com">trade@terrafrescatrading.com</a>
      <span class="off">Brazil</span>
      <span>Av. Pres. Ant&#244;nio Carlos, 4048<br>Pampulha, Belo Horizonte &#8212; MG<br>31270-000</span>
      <span class="off">United States</span>
      <span>433 Plaza Real, Suite 275<br>Boca Raton, FL 33432</span>
      <a href="{WA_US}" target="_blank" rel="noopener">WhatsApp &#183; +1 954 352 3599</a>
    </div>
  </div>
  <div class="fbot"><span>{K.TRADE_NAME}</span><span class="flegal">{K.LEGAL_LINKS}</span></div>
</footer>
<button class="to-top" id="toTop" type="button" aria-label="Back to top"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M6 11l6-6 6 6"/></svg></button>
<script>
(function(){{var b=document.getElementById("toTop");if(!b)return;
b.addEventListener("click",function(){{window.scrollTo({{top:0,behavior:"smooth"}})}});
addEventListener("scroll",function(){{b.classList.toggle("on",scrollY>innerHeight*0.9)}},{{passive:true}});}})();
</script>
</body>
</html>
"""


def availability(p):
    if p.get("availability_note"):
        return "<p>" + html.escape(p["availability_note"]) + "</p>"
    return calendar(p["peak"], p["available"])


def research_sources(p):
    if not p.get("sources"):
        return ""
    links = "".join(f"<li><a href='{html.escape(url, quote=True)}'>{html.escape(title)}</a></li>" for title, url in p["sources"])
    return "<section class='pblock'><h2>Research sources</h2><p class='sm'>Agronomy references checked September 2026. Available lots and commercial specifications are confirmed per programme.</p><ul>" + links + "</ul></section>"


def product_page(p):
    url = f"{SITE}/produce/{p['slug']}/"
    organic = ("<p>" + html.escape(D.ORGANIC_NOTE) + "</p>"
               + ("<p class='tbc'>Organic availability on this line is confirmed per programme &#8212; "
                  "ask us what is certified for the season you are buying.</p>"
                  if p.get("organic") == "TBC" else
                  f"<p>{html.escape(p.get('organic',''))}</p>"))

    variants = ""
    if p.get("variants"):
        variants = ("<section class='pblock'><h2>Types we trade</h2>"
                    "<div class='colours'>" + "".join(
            f"<a class='colour' href='/produce/{p['slug']}/{v['slug']}/'>"
            f"<img src='/assets/{v['crate']}.webp' alt='Crate of {html.escape(v['name'].lower())}' loading='lazy'>"
            f"<h3>{html.escape(v['name'])}</h3>"
            f"<p class='sm'>{html.escape(v['blurb'])}</p>"
            f"<span class='go'>See this type &#8594;</span></a>"
            for v in p["variants"]) + "</div></section>")

    body = f"""<main class='prod'>
<div class='phero'>
  <div>
    <p class='kick'>{html.escape(p['tag'])} &#183; Brazil</p>
    <h1>{html.escape(p['name'])}</h1>
    <p class='latin'>{html.escape(p['latin'])}</p>
    <p class='lede'>{html.escape(p['blurb'])}</p>
    <div class='bcta'>
      <a class='bbtn solid' href='{WA_US}' target='_blank' rel='noopener'>Ask about {html.escape(p['name'].lower())}</a>
      <a class='bbtn' href='mailto:trade@terrafrescatrading.com'>Request a quote</a>
    </div>
  </div>
  <img class='pcrate' src='/assets/{p['crate']}.webp' alt='Crate of Brazilian {html.escape(p['name'].lower())}'>
</div>

<section class='pblock'>
  <h2>Availability through the year</h2>
  {availability(p)}
  {f"<p>{html.escape(p['second_window'])}</p>" if p.get('second_window') else ""}
</section>

<div class='pgrid'>
  <section class='pblock'>
    <h2>Varieties</h2>
    <ul class='pills'>{"".join(f"<li>{html.escape(v)}</li>" for v in p['varieties'])}</ul>
  </section>
  <section class='pblock'>
    <h2>Where it grows</h2>
    <ul class='pills alt'>{"".join(f"<li>{html.escape(s)}</li>" for s in p['states'])}</ul>
    <p class='sm'>{html.escape(D.REACH_NOTE)}</p>
  </section>
</div>

<section class='pblock'>
  <h2>What matters on this line</h2>
  <p>{html.escape(p['notes'])}</p>
  {f"<p><a href='{p['link']}'>Read more &#8594;</a></p>" if p.get('link') else ""}
</section>

{variants}
{research_sources(p)}

<section class='pblock'>
  <h2>Organic</h2>
  {organic}
</section>

<section class='pblock volume'>
  <h2>Volume and packing</h2>
  <p>Volume is agreed per programme rather than quoted from a list. Tell us the weekly quantity,
  the calibre and the format you need, and the window you need it in, and we will tell you what
  Brazil can actually deliver against it.</p>
  <div class='bcta'>
    <a class='bbtn solid' href='{WA_US}' target='_blank' rel='noopener'>Tell us your programme</a>
  </div>
</section>

<nav class='pnext'><h2>Other lines</h2><div class='cards'>{"".join(
  f"<a class='card' href='/produce/{o['slug']}/'><span class='kick'>{html.escape(o['tag'])}</span>"
  f"<h2>{html.escape(o['name'])}</h2><p>{html.escape(o['blurb'])}</p></a>"
  for o in D.PRODUCTS if o['slug'] != p['slug'])}</div></nav>
</main>"""

    desc = (f"{p['name']} from Brazil — {', '.join(p['varieties'][:3])}. "
            f"Grown in {', '.join(s.split(' (')[0] for s in p['states'][:3])}. "
            f"{p['blurb']}")
    d = ROOT / "produce" / p["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        shell(f"{p['name']} from Brazil — varieties, season and sourcing | Terra Fresca",
              desc[:300], url, body), encoding="utf-8")


def variant_page(parent, v):
    url = f"{SITE}/produce/{parent['slug']}/{v['slug']}/"
    body = f"""<main class='prod'>
<p class='crumb'><a href='/produce/'>Produce</a> &#8250; <a href='/produce/{parent['slug']}/'>{html.escape(parent['name'])}</a> &#8250; <span>{html.escape(v['name'])}</span></p>
<div class='phero'>
  <div>
    <p class='kick'>{html.escape(parent['tag'])} &#183; Brazil</p>
    <h1>{html.escape(v['name'])}</h1>
    <p class='lede'>{html.escape(v['blurb'])}</p>
    <div class='bcta'>
      <a class='bbtn solid' href='{WA_US}' target='_blank' rel='noopener'>Ask about {html.escape(v['name'].lower())}</a>
      <a class='bbtn' href='mailto:trade@terrafrescatrading.com'>Request a quote</a>
    </div>
  </div>
  <img class='pcrate' src='/assets/{v['crate']}.webp' alt='Crate of {html.escape(v['name'].lower())}'>
</div>
<section class='pblock'><h2>Varieties</h2>
  <ul class='pills'>{"".join(f"<li>{html.escape(x)}</li>" for x in v['varieties'])}</ul></section>
<section class='pblock'><h2>Availability through the year</h2>
  {availability(dict(parent, **v))}</section>
<section class='pblock'><h2>Where it grows</h2>
  <ul class='pills alt'>{"".join(f"<li>{html.escape(x)}</li>" for x in parent['states'])}</ul>
  <p class='sm'>{html.escape(D.REACH_NOTE)}</p></section>
<section class='pblock'><h2>What matters on this type</h2><p>{html.escape(v['notes'])}</p></section>
{research_sources(v)}
<section class='pblock'><h2>Organic</h2><p>Organic certification and availability are confirmed per programme. Ask what is certified for the season and destination you are buying for.</p></section>
<section class='pblock volume'><h2>Volume and packing</h2>
  <p>Volume is agreed per programme rather than quoted from a list. Tell us the weekly quantity,
  the calibre and the format you need, and the window you need it in.</p>
  <div class='bcta'><a class='bbtn solid' href='{WA_US}' target='_blank' rel='noopener'>Tell us your programme</a></div>
</section>
<nav class='pnext'><h2>Other {html.escape(parent['name'].lower())} types</h2><div class='cards'>{"".join(
  f"<a class='card' href='/produce/{parent['slug']}/{o['slug']}/'><span class='kick'>{html.escape(parent['tag'])}</span>"
  f"<h2>{html.escape(o['name'])}</h2><p>{html.escape(o['blurb'])}</p></a>"
  for o in parent['variants'] if o['slug'] != v['slug'])}</div></nav>
</main>"""
    desc = f"{v['name']} from Brazil — {', '.join(v['varieties'][:3])}. {v['blurb']}"
    d = ROOT / "produce" / parent["slug"] / v["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        shell(f"{v['name']} from Brazil — varieties and season | Terra Fresca",
              desc[:300], url, body), encoding="utf-8")


def index_page():
    cards = "".join(
        f"<a class='pcard' href='/produce/{p['slug']}/'>"
        f"<img src='/assets/{p['crate']}.webp' alt='Crate of Brazilian {html.escape(p['name'].lower())}' loading='lazy'>"
        f"<span class='kick'>{html.escape(p['tag'])}</span>"
        f"<h2>{html.escape(p['name'])}</h2><p>{html.escape(p['blurb'])}</p></a>"
        for p in D.PRODUCTS)
    body = ("<div class='masthead'><div class='mwrap'>"
            "<p class='kick'>Terra Fresca &#183; Produce</p>"
            "<h1>What Brazil can send you</h1>"
            "<p class='lede'>Every line we trade, with the varieties, the growing states and the "
            "months each one is actually available. We represent farms across Brazil rather than a "
            "fixed grower list, so the supply base is built around your programme.</p>"
            "</div></div>"
            f"<main class='index'><div class='pcards'>{cards}</div>"
            "<section class='pblock volume'><h2>Not seeing a line?</h2>"
            "<p>Brazil grows a great deal more than this. If you need something that is not listed, "
            "tell us the specification and the window and we will find out whether it can be done.</p>"
            f"<div class='bcta'><a class='bbtn solid' href='{WA_US}' target='_blank' rel='noopener'>Ask us</a></div>"
            "</section></main>")
    (ROOT / "produce" / "index.html").write_text(
        shell("Brazilian fresh produce — varieties, seasons and availability | Terra Fresca",
              "Every fresh produce line Terra Fresca trades out of Brazil: mango, seedless grape, "
              "melon, papaya, lime, banana, pineapple, watermelon, avocado, ginger, sweet potato "
              "passion fruit, onion and yuca — with varieties, growing states and availability guidance.",
              f"{SITE}/produce/", body), encoding="utf-8")



# ---------------------------------------------------------------- standalone
SERVICES = [('Fresh sourcing', 'We buy at the farm gate, not on the open market.', "We represent farms across Brazil and build the supply base around the programme rather than around one estate's capacity. That means naming the farms supplying you, giving you their GLOBALG.A.P. number so you can verify it yourself, and agreeing variety, calibre and brix as a specification rather than a hope."), ('Cold chain', 'Pre-cooling is the job, not an optimisation.', 'A reefer circulates air at a set temperature; it does not pull heat out of warm fruit. Pulp temperature is logged at loading and set-point through the voyage, and the download comes with the shipment rather than on request. Set-points are specified per programme — variety, maturity and transit time all move the right number.'), ('Ocean and air freight', 'Weekly reefer capacity, and air when the window is short.', 'We ship out of Santos, Itajai, Pecem and Natal and choose the port against the packhouse, not against habit — northeastern fruit going to Europe should not spend two days on a truck to Santos first. Same-week air lift via GRU for the lines and windows where a vessel will not make it.'), ('Customs and documentation', 'MAPA certification handled in-house, checked against the destination.', "Phytosanitary certification, additional declaration wording, certificate of origin and destination compliance sit with the same team that sourced the fruit. The document set is reviewed against your broker's requirements before the container loads rather than after it arrives.")]


def simple(slug, title, desc, body, extra_head=""):
    d = ROOT / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        shell(title, desc, f"{SITE}/{slug}/", body, extra_head), encoding="utf-8")


def services_page():
    blocks = "".join(
        f"<section class='pblock srv'><p class='kick'>0{i+1} / 04</p><h2>{html.escape(n)}</h2>"
        f"<p class='lede'>{html.escape(t)}</p><p>{html.escape(b)}</p></section>"
        for i, (n, t, b) in enumerate(SERVICES))
    body = ("<div class='masthead'><div class='mwrap'><p class='kick'>Terra Fresca &#183; Services</p>"
            "<h1>One accountable team, farm gate to your dock</h1>"
            "<p class='lede'>We are a trading house, not a carrier and not a broker. We buy the fruit, "
            "own the container, run the cold chain and the paperwork, and sell to you on one invoice.</p>"
            "</div></div>"
            f"<main class='prod'>{blocks}"
            "<section class='pblock volume'><h2>Who owns the fruit while it is on the water?</h2>"
            "<p>That one question separates a trading house from a broker. If the answer is "
            "&#8216;the grower&#8217; or &#8216;it depends&#8217;, you are carrying the risk. "
            "We buy at the farm gate, so we are not indifferent to how it arrives.</p>"
            "<div class='bcta'><a class='bbtn solid' href='/contact/'>Talk to us</a>"
            "<a class='bbtn' href='/blog/what-a-trading-house-actually-does/'>Read more</a></div>"
            "</section></main>")
    simple("services", "Services — sourcing, cold chain, freight and customs | Terra Fresca",
           "Fresh sourcing from named Brazilian farms, a logged cold chain, weekly reefer capacity "
           "out of four ports plus air freight, and MAPA certification handled in-house.", body)


def about_page():
    body = ("<div class='masthead'><div class='mwrap'><p class='kick'>Terra Fresca &#183; About</p>"
            "<h1>Fifteen years in the same valleys</h1>"
            "<p class='lede'>Terra Fresca Trading has been buying and moving Brazilian produce for "
            "over fifteen years, with more than thirty partner farms and retail operations across "
            "Minas Gerais and S&#227;o Paulo.</p></div></div>"
            "<main class='prod'>"
            "<div class='pgrid'>"
            "<section class='pblock'><h2>What we are</h2>"
            "<p>A produce trading house. We buy fruit and vegetables directly from certified "
            "Brazilian growers, take ownership of every container we move, run the cold chain and "
            "the export paperwork ourselves, and sell wholesale to importers, distributors and "
            "retail chains worldwide.</p>"
            "<p>The grower is paid for the fruit. You buy from one seller, on one invoice, with one "
            "team answerable for it.</p></section>"
            "<section class='pblock'><h2>What that changes</h2>"
            "<p>A broker introduces you to a grower and takes a commission. When the container "
            "arrives warm, they are not a party to the sale.</p>"
            "<p>Because we have already paid for the fruit, there is no version of this where we are "
            "indifferent to how it arrives. That is the whole argument for the model.</p></section>"
            "</div>"
            "<section class='pblock'><h2>Where we are</h2>"
            "<div class='pgrid'>"
            "<div><p class='kick'>Brazil</p><p>Av. Pres. Ant&#244;nio Carlos, 4048 &#8212; Pampulha<br>"
            "Belo Horizonte &#8212; MG, 31270-000<br><a href='https://wa.me/5531987770220' "
            "target='_blank' rel='noopener'>WhatsApp +55 31 98777-0220</a></p></div>"
            "<div><p class='kick'>United States</p><p>433 Plaza Real, Suite 275<br>"
            "Boca Raton, FL 33432<br><a href='https://wa.me/19543523599' target='_blank' "
            "rel='noopener'>WhatsApp +1 954 352 3599</a></p></div></div></section>"
            "<section class='pblock volume'><h2>Start a programme</h2>"
            "<p>Tell us the line, the weekly volume, the format and the window. We will tell you "
            "what Brazil can actually deliver against it.</p>"
            "<div class='bcta'><a class='bbtn solid' href='/contact/'>Contact us</a>"
            "<a class='bbtn' href='/produce/'>See the produce</a></div></section></main>")
    simple("about", "About Terra Fresca Trading — a Brazilian produce trading house",
           "Over fifteen years trading Brazilian fresh produce, with more than thirty partner farms "
           "and retail across Minas Gerais and Sao Paulo. Offices in Belo Horizonte and Boca Raton.", body)


FORM_HEAD = '<link rel="stylesheet" href="/scripts/inquiry.css">'


def contact_page():
    form = K.inquiry_form(
        "contact", products=[p["name"] for p in D.PRODUCTS],
        heading="Send a trade inquiry",
        intro="Tell us the line, the volume and where it needs to land. Your inquiry goes "
              "straight to the trade desk, and we reply by email or WhatsApp.")
    body = ("<div class='masthead'><div class='mwrap'><p class='kick'>Terra Fresca &#183; Contact</p>"
            "<h1>Tell us what you need and when</h1>"
            "<p class='lede'>Send the form below, or message us on WhatsApp. If you can include the "
            "line, the weekly volume, the format and the window you need it in, we can usually answer "
            "the same day.</p>"
            "</div></div>"
            "<main class='prod'>"
            "<div class='cgrid'>"
            f"<div class='cform'>{form}</div>"
            "<aside class='cside'>"
            "<section class='pblock'><h2>Brazil</h2>"
            "<p>Av. Pres. Ant&#244;nio Carlos, 4048 &#8212; Pampulha<br>Belo Horizonte &#8212; MG<br>31270-000</p>"
            "<div class='bcta'><a class='bbtn solid' href='https://wa.me/5531987770220' target='_blank' "
            "rel='noopener'>WhatsApp +55 31 98777-0220</a></div></section>"
            "<section class='pblock'><h2>United States</h2>"
            "<p>433 Plaza Real, Suite 275<br>Boca Raton, FL 33432</p>"
            "<div class='bcta'><a class='bbtn solid' href='" + WA_US + "' target='_blank' "
            "rel='noopener'>WhatsApp +1 954 352 3599</a></div></section>"
            "<section class='pblock'><h2>By email</h2>"
            "<p><a href='mailto:trade@terrafrescatrading.com'>trade@terrafrescatrading.com</a><br>"
            "Monday to Friday, 8:00&#8211;18:00 BRT</p></section>"
            "</aside></div>"
            "<section class='pblock volume'><h2>What to include</h2>"
            "<p>An enquiry we can answer immediately usually has four things in it:</p>"
            "<ul class='pills alt'><li>The line and variety</li><li>Weekly volume</li>"
            "<li>Pack format and calibre</li><li>The window and destination port</li></ul>"
            "<p class='sm'>If you are not sure on format or calibre, say so &#8212; that is a "
            "conversation, not a blocker.</p></section></main>")
    simple("contact", "Contact Terra Fresca Trading — Brazil and United States",
           "Send Terra Fresca a trade inquiry, or talk to us on WhatsApp or by email. Offices in "
           "Belo Horizonte, Minas Gerais and Boca Raton, Florida.", body, FORM_HEAD)


# ---------------------------------------------------------------- legal pages
LEGAL_UPDATED = "22 December 2026"
ENTITY = ("Terra Fresca Trading is a trade name of Bash Construction Group LLC, "
          "433 Plaza Real, Suite 275, Boca Raton, FL 33432, United States")


def legal(slug, kick, h1, lede, sections, title, desc):
    toc = "".join(f"<li><a href='#{sid}'>{html.escape(h)}</a></li>" for sid, h, _ in sections)
    secs = "".join(f"<section class='lsec' id='{sid}'><h2>{html.escape(h)}</h2>{b}</section>"
                   for sid, h, b in sections)
    body = ("<div class='masthead'><div class='mwrap'>"
            f"<p class='kick'>Terra Fresca &#183; {kick}</p><h1>{h1}</h1>"
            f"<p class='lede'>{lede}</p>"
            f"<p class='lupd'>Last updated {LEGAL_UPDATED}</p></div></div>"
            "<main class='legal'>"
            f"<nav class='ltoc' aria-label='On this page'><p class='kick'>On this page</p><ol>{toc}</ol></nav>"
            f"<article class='ldoc'>{secs}</article></main>")
    simple(slug, title, desc, body)


def privacy_page():
    S = [
        ("who", "Who we are",
         f"<p>{ENTITY} (&#8220;Terra Fresca&#8221;, &#8220;we&#8221;, &#8220;us&#8221;). We buy fresh "
         "fruit and vegetables from growers in Brazil and sell them wholesale to importers, distributors "
         "and retailers. We are the controller of the personal information described here. We also "
         "work from Av. Pres. Ant&#244;nio Carlos, 4048, Pampulha, Belo Horizonte &#8212; MG, "
         "31270-000, Brazil.</p>"
         "<p>Questions about this policy or your information: "
         "<a href='mailto:trade@terrafrescatrading.com'>trade@terrafrescatrading.com</a>.</p>"),
        ("collect", "What we collect",
         "<p>We collect only what you send us and what we need to answer and trade with you:</p>"
         "<ul>"
         "<li><b>Inquiry forms on this website:</b> your name, company, country, email address, "
         "phone or WhatsApp number, the products you are interested in, estimated volume, destination "
         "port or airport and your message. We also record the page you sent it from, the date and "
         "time, and the consent notice shown next to the Submit button.</li>"
         "<li><b>Email, WhatsApp and text messages:</b> your contact details and whatever you write "
         "to us, including attachments such as specifications or purchase orders.</li>"
         "<li><b>Business dealings:</b> the details needed to quote, contract, invoice, ship and clear "
         "an order: company and billing details, delivery addresses, consignee and notify-party "
         "details, payment records and shipping documents.</li>"
         "<li><b>Technical information:</b> when you visit the site, our hosting provider processes "
         "your IP address and browser details to deliver the page and protect it from abuse. If you "
         "arrive from an advertisement or a campaign link, we keep the campaign tags of that link "
         "(for example utm_source) with your inquiry so we know how you found us.</li>"
         "</ul>"
         "<p>We do not ask for, and ask you not to send, sensitive personal information.</p>"),
        ("use", "How we use it",
         "<ul>"
         "<li>To answer your inquiry and send quotations, availability and samples information.</li>"
         "<li>To arrange, document and deliver orders: contracts, invoices, payment, phytosanitary and "
         "customs paperwork, freight and shipment updates.</li>"
         "<li>To contact you by email, phone, WhatsApp or text message about your request and your "
         "orders (see our <a href='/sms-terms/'>Texting (SMS) Terms</a>).</li>"
         "<li>To keep business, tax and customs records the law requires.</li>"
         "<li>To keep the site and our systems secure and to stop spam and fraud.</li>"
         "</ul>"
         "<p>Legal bases (for LGPD and GDPR purposes): taking steps at your request before a contract "
         "and performing it; our legitimate interest in answering and developing trade inquiries; "
         "compliance with legal obligations; and your consent where we ask for it, which you can "
         "withdraw at any time.</p>"),
        ("sms", "Text messages and mobile information",
         "<p>If you give us a mobile number, we use it only to message you about your request, "
         "quotations, scheduling, orders, payments and shipments. Reply STOP to any text to opt "
         "out and HELP for help. Full details are in our <a href='/sms-terms/'>Texting (SMS) Terms</a>.</p>"
         "<p class='lnote'><b>No mobile information will be shared with third parties or affiliates for "
         "marketing or promotional purposes. Text messaging originator opt-in data and consent will "
         "not be shared with any third parties.</b></p>"),
        ("share", "Who we share it with",
         "<p>We do not sell personal information, and we do not share it for anyone else&#8217;s "
         "marketing. We share it only as needed to do business with you:</p>"
         "<ul>"
         "<li><b>Service providers</b> who work on our behalf under confidentiality and data-protection "
         "terms: website hosting and security, our customer-records and messaging platform (which "
         "stores inquiries and sends our emails and texts), email, WhatsApp and telephone carriers, "
         "and accounting.</li>"
         "<li><b>Parties to your shipment</b> when an order requires it: growers and packhouses, "
         "freight forwarders, shipping lines and airlines, customs brokers, inspection and certification "
         "bodies, insurers and banks.</li>"
         "<li><b>Authorities</b> when the law requires it, such as customs, tax and phytosanitary "
         "authorities in Brazil, the United States or the destination country.</li>"
         "</ul>"
         "<p>The text-messaging restriction in the section above applies to all of these.</p>"),
        ("transfer", "International transfers",
         "<p>We work between Brazil, the United States and our buyers&#8217; countries, so your "
         "information may be processed in any of them. When we transfer personal information out of "
         "Brazil or the European Economic Area we rely on the transfer mechanisms the law allows, such "
         "as the need to perform a contract with you or standard contractual clauses with providers.</p>"),
        ("retain", "How long we keep it",
         "<ul>"
         "<li>Inquiries that do not become business: up to 24 months after our last contact, then "
         "deleted.</li>"
         "<li>Customer, contract, invoice and shipping records: as long as the law requires for tax, "
         "customs and accounting purposes (generally 5 to 10 years).</li>"
         "<li>Records of text-message consent and opt-outs: as long as we may message you and for "
         "up to 5 years afterwards, so we can show we respected your choice.</li>"
         "</ul>"),
        ("rights", "Your rights",
         "<p>Wherever you are, you can ask us to:</p>"
         "<ul><li>confirm whether we hold information about you and give you a copy;</li>"
         "<li>correct information that is wrong or incomplete;</li>"
         "<li>delete information, or anonymise or block it, where we no longer need it or hold it "
         "unlawfully;</li>"
         "<li>tell you who we have shared it with;</li>"
         "<li>move it to another provider (portability);</li>"
         "<li>stop using it for a purpose you object to, or withdraw consent you gave.</li></ul>"
         "<p><b>Brazil (LGPD, Lei 13.709/2018):</b> these include the rights in article 18. You can "
         "also complain to the Autoridade Nacional de Prote&#231;&#227;o de Dados (ANPD).</p>"
         "<p><b>European Economic Area and United Kingdom (GDPR / UK GDPR):</b> you also have the "
         "right to restrict processing and to complain to your local data protection authority.</p>"
         "<p><b>United States:</b> residents of states with consumer privacy laws can make the same "
         "requests. We do not sell or share personal information for targeted advertising.</p>"
         "<p>To make a request, email <a href='mailto:trade@terrafrescatrading.com'>"
         "trade@terrafrescatrading.com</a> with the subject &#8220;Privacy request&#8221;. We may ask "
         "you to confirm your identity, and we answer within 15 days, or sooner where the law "
         "requires. This mailbox also acts as our contact for the data protection officer "
         "(encarregado) under the LGPD.</p>"),
        ("cookies", "Cookies and similar tools",
         "<p>This site does not use advertising cookies. It stores small items in your browser so it "
         "works: your chosen language (the translation service sets this when you choose a language) "
         "and the campaign link you arrived from, kept for up to 90 days. Fonts are loaded from Google "
         "Fonts and on-demand translation is provided by GTranslate, so those services receive your "
         "IP address when they deliver their files. You can clear these items in your browser "
         "settings at any time.</p>"),
        ("security", "Security",
         "<p>The site is served only over HTTPS. Inquiries are sent encrypted to our records platform "
         "and access is limited to the people who handle your request. No system is perfectly secure; "
         "if we learn of a breach that affects you we will tell you and the authorities as the law "
         "requires.</p>"),
        ("children", "Children",
         "<p>This is a business-to-business site. It is not meant for children and we do not knowingly "
         "collect information from anyone under 18.</p>"),
        ("changes", "Changes to this policy",
         "<p>We will post any change on this page with a new &#8220;last updated&#8221; date. If a change "
         "is significant we will tell you by email before it applies to information we already hold.</p>"),
        ("contact", "Contact",
         "<p>Terra Fresca Trading (Bash Construction Group LLC)<br>433 Plaza Real, Suite 275, Boca Raton, "
         "FL 33432, United States<br>Av. Pres. Ant&#244;nio Carlos, 4048, Pampulha, Belo Horizonte "
         "&#8212; MG, 31270-000, Brazil<br><a href='mailto:trade@terrafrescatrading.com'>"
         "trade@terrafrescatrading.com</a></p>"),
    ]
    legal("privacy", "Privacy", "Privacy Policy",
          "What we collect when you contact Terra Fresca Trading, why, who sees it, how long we keep "
          "it and how to reach us about it.", S,
          "Privacy Policy | Terra Fresca Trading",
          "How Terra Fresca Trading handles information from inquiry forms, email, WhatsApp and "
          "text messages, and your rights under the LGPD and GDPR.")


def sms_terms_page():
    S = [
        ("program", "Program",
         "<p><b>Program name:</b> Terra Fresca Trading order and shipment updates.</p>"
         f"<p>{ENTITY}. This program sends text messages to buyers and business contacts who ask us "
         "for a quotation or who trade with us.</p>"),
        ("messages", "What we send",
         "<p>Messages are about your own request and orders only:</p>"
         "<ul><li>replies to your inquiry;</li><li>quotations and availability;</li>"
         "<li>scheduling of calls, samples and inspections;</li>"
         "<li>order confirmations and payment updates;</li>"
         "<li>shipment updates such as loading, departure, arrival and documents.</li></ul>"
         "<p>We do not send marketing or promotional texts under this program.</p>"),
        ("optin", "How you join",
         "<p>You join by sending our website inquiry form with your mobile number. The notice next to "
         "the Submit button reads: &#8220;" + K.SMS_NOTICE + "&#8221; You can also join by texting us "
         "first or by asking us in writing to text you. Consent is not a condition of buying from us.</p>"),
        ("frequency", "Message frequency and cost",
         "<p>Message frequency varies with your inquiry and orders. Msg &amp; data rates may apply, "
         "according to your mobile plan.</p>"),
        ("stop", "Opting out and help",
         "<p><b>Reply STOP to opt out, HELP for help.</b> When you reply STOP (or END, CANCEL, "
         "UNSUBSCRIBE or QUIT) we send one message confirming you are unsubscribed and then stop "
         "texting that number. To join again, reply START or ask us.</p>"
         "<p>Reply HELP for help, or contact <a href='mailto:trade@terrafrescatrading.com'>"
         "trade@terrafrescatrading.com</a>.</p>"),
        ("carriers", "Carriers",
         "<p>Carriers are not liable for delayed or undelivered messages. Delivery depends on your "
         "carrier and network coverage.</p>"),
        ("privacy", "Privacy",
         "<p>Your number and messages are handled under our <a href='/privacy/'>Privacy Policy</a>. "
         "No mobile information will be shared with third parties or affiliates for marketing or "
         "promotional purposes. Text messaging originator opt-in data and consent will not be shared "
         "with any third parties.</p>"),
        ("support", "Support",
         "<p>Email <a href='mailto:trade@terrafrescatrading.com'>trade@terrafrescatrading.com</a>, "
         "Monday to Friday, 8:00&#8211;18:00 BRT.</p>"
         "<p>We may update these terms; the current version is always on this page.</p>"),
    ]
    legal("sms-terms", "Texting terms", "Texting (SMS) Terms",
          "How text messages from Terra Fresca Trading work: what we send, how often, and how to stop "
          "them at any time.", S,
          "Texting (SMS) Terms | Terra Fresca Trading",
          "Terra Fresca Trading order and shipment updates by text message: what we send, message "
          "frequency, Msg & data rates, Reply STOP to opt out, HELP for help.")


def main():
    n = 0
    for p in D.PRODUCTS:
        product_page(p)
        for v in p.get("variants", []):
            variant_page(p, v); n += 1
    index_page()
    services_page()
    about_page()
    contact_page()
    privacy_page()
    sms_terms_page()
    print(f"produce: {len(D.PRODUCTS)} product pages, {n} type pages, + index")


if __name__ == "__main__":
    main()
