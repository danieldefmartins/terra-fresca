"""Shared pieces used by every builder (build.py, buildproduce.py, buildblog.py).

  LEGAL_LINE        footer copyright + trade-name line + Privacy / Texting Terms links
  inquiry_form()    the trade inquiry form that posts into the lead inbox
                    (behaviour in scripts/inquiry.js, styles in scripts/inquiry.css)
"""
import html

TRADE_NAME = ("&#169; 2026 Terra Fresca Trading. Terra Fresca Trading is a trade name of "
              "Bash Construction Group LLC.")
LEGAL_LINKS = ('<a href="/privacy/">Privacy Policy</a>'
               '<a href="/sms-terms/">Texting (SMS) Terms</a>')

# Must match, word for word, the consent notice published on the inbox form
# (scripts/inquiry.js NOTICE): it is what the inbox stores as consent evidence.
SMS_NOTICE = ("By submitting this form, you agree to receive text messages from Terra Fresca "
              "Trading about your request (quotes, scheduling, order and shipment updates). "
              "Message frequency varies. Msg &amp; data rates may apply. Reply STOP to opt out. "
              "We will never sell or share your information.")


def _field(name, label, *, kind="text", required=False, full=False, placeholder="",
           auto="", hint="", extra=""):
    req = " required" if required else ""
    opt = "" if required else " <small>(optional)</small>"
    ph = f' placeholder="{placeholder}"' if placeholder else ""
    ac = f' autocomplete="{auto}"' if auto else ""
    fid = f"tf-{name}-{{uid}}"
    control = (f'<textarea id="{fid}" name="{name}" rows="4"{ph}{req}{extra}></textarea>'
               if kind == "textarea" else
               f'<input id="{fid}" name="{name}" type="{kind}"{ph}{ac}{req}{extra}>')
    return (f'<div class="tf-field{" full" if full else ""}">'
            f'<label for="{fid}">{label}{opt}{hint}</label>{control}'
            f'<span class="tf-err" aria-live="polite"></span></div>')


def inquiry_form(uid, products=None, heading="Request a quotation", heading_tag="h2",
                 intro=""):
    """The inquiry form. `products` (list of names) turns the product field into
    tap-to-select chips; without it the field is a short text box."""
    if products:
        chips = "".join(
            f'<label class="tf-chip"><input type="checkbox" name="product" value="{html.escape(p)}">'
            f'<span>{html.escape(p)}</span></label>' for p in products)
        product_field = (
            '<fieldset class="tf-field full"><legend>Products of interest</legend>'
            f'<div class="tf-chips">{chips}</div>'
            f'<input id="tf-products-{uid}" name="products" type="text" aria-label="Other products"'
            ' placeholder="Other lines or varieties, e.g. Palmer mango, calibre 8&#8211;10"'
            ' style="margin-top:6px"><span class="tf-err" aria-live="polite"></span></fieldset>')
    else:
        product_field = _field("products", "Products of interest", full=True,
                               placeholder="e.g. Tahiti lime, Palmer mango")
    fields = (
        _field("name", "Name", required=True, auto="name")
        + _field("company", "Company", required=True, auto="organization")
        + _field("email", "Email", kind="email", required=True, auto="email",
                 extra=' inputmode="email" autocapitalize="off" spellcheck="false"')
        + _field("phone", "Phone / WhatsApp", kind="tel", auto="tel",
                 placeholder="+ country code and number", extra=' inputmode="tel"')
        + (_field("country", "Country", auto="country-name")
           + _field("destination", "Destination port or airport",
                    placeholder="e.g. Rotterdam, JFK, Jebel Ali") if products else "")
        + product_field
        + (_field("volume", "Estimated volume", full=True,
                  placeholder="e.g. 2 &#215; 40ft reefers a week, or 8 pallets by air") if products else "")
        + _field("message", "Message", kind="textarea", full=True,
                 placeholder="Pack format, calibre, window, certifications you need&#8230;")
    ).replace("{uid}", uid)
    intro_html = f'<p class="tf-intro">{intro}</p>' if intro else ""
    return f"""<div class="tf-inquiry" id="inquiry-{uid}">
<{heading_tag}>{heading}</{heading_tag}>{intro_html}
<form data-tf-inquiry novalidate>
<div class="tf-grid">{fields}</div>
<div class="tf-hp" aria-hidden="true"><label>Website<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
<div class="tf-send">
<button class="tf-submit" type="submit"><span class="tf-idle">Send inquiry</span><span class="tf-busy">Sending&#8230;</span></button>
<p class="tf-consent"><span class="tf-consent-text">{SMS_NOTICE}</span> <a href="/privacy/">Privacy Policy</a> &#183; <a href="/sms-terms/">Texting Terms</a></p>
</div>
<div class="tf-status" role="alert" tabindex="-1" hidden></div>
<noscript><p class="tf-status is-error">This form needs JavaScript. Email <a href="mailto:trade@terrafrescatrading.com">trade@terrafrescatrading.com</a> or message us on <a href="https://wa.me/19543523599">WhatsApp</a>.</p></noscript>
</form>
<div class="tf-done" tabindex="-1" hidden>
<div class="tf-tick" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>
<h3>Thank you, <span class="tf-done-name"></span>. Your inquiry is with the trade desk.</h3>
<p>We reply by email or WhatsApp, Monday to Friday, 8:00&#8211;18:00 BRT. If it is urgent, message us on <a href="https://wa.me/19543523599" target="_blank" rel="noopener">WhatsApp +1 954 352 3599</a>.</p>
</div>
</div>"""
