/* Terra Fresca — trade inquiry form.
 *
 * Every inquiry goes straight to the trade desk's lead inbox through its public
 * form API (signed form token, then a direct submit). Nothing is ever lost
 * silently: if the inbox cannot be reached, the visitor gets a call button and an
 * email link that already carries what they typed.
 *
 *   GET  {API}/public/website/forms/{SLUG}   -> signed token + live form definition
 *   POST {API}/public/website/direct-submit  -> the inquiry (idempotent key, honeypot)
 *
 * The form must be at least 2 s old before it is sent (the API refuses faster
 * submits), the SMS notice shown by the button must be the notice the inbox
 * records as consent evidence, and any field the inbox does not have is folded
 * into the message so no detail is dropped.
 */
(() => {
  const API = 'https://api.get360crm.com/public/website/';
  const SLUG = 'terra-fresca-trading-inquiry';
  const WORKSPACE = 'c0e4c4dc-528d-4884-8c91-1d484968592a';
  const EMAIL = 'trade@terrafrescatrading.com';
  // Calls only. The page's own tel: link carries the visitor's country number (the
  // Worker swaps it for Canada); the US number is the default.
  function callNumber() {
    const a = document.querySelector('a[href^="tel:+"]');
    const tel = (a && a.getAttribute('href').slice(4)) || '+17546636543';
    const d = tel.replace(/\D/g, '');
    const text = d.length === 11 && d[0] === '1' ? `+1 ${d.slice(1, 4)}-${d.slice(4, 7)}-${d.slice(7)}` : tel;
    return {tel, text};
  }
  const NOTICE = 'By submitting this form, you agree to receive text messages from Terra Fresca Trading about your request (quotes, scheduling, order and shipment updates). Message frequency varies. Msg & data rates may apply. Reply STOP to opt out. We will never sell or share your information.';
  // The wording a new form starts with, in case the form's notice was left at its default.
  const NOTICE_DEFAULT = 'By submitting this form, you agree to receive text messages from Terra Fresca Trading about your request (quotes, scheduling, project updates). Message frequency varies. Msg & data rates may apply. Reply STOP to opt out. We will never sell or share your information.';
  const MIN_AGE = 2600;
  const MAX_AGE = 90 * 60 * 1000;
  const LABELS = {company: 'Company', country: 'Country', products: 'Products of interest',
    volume: 'Estimated volume', destination: 'Destination port / airport'};

  /* ---------------- attribution (first and last touch, 90 days) ---------------- */
  const TOUCH_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'utm_id',
    'gclid', 'gbraid', 'wbraid', 'fbclid', 'msclkid'];
  const STORE = 'tf_touch';
  function captureTouch() {
    try {
      const q = new URLSearchParams(location.search);
      const touch = {};
      TOUCH_KEYS.forEach(k => { const v = q.get(k); if (v) touch[k] = v.slice(0, 500); });
      let ref = '';
      try { if (document.referrer) { const r = new URL(document.referrer); if (r.host !== location.host) ref = r.origin; } } catch {}
      const saved = JSON.parse(localStorage.getItem(STORE) || 'null');
      const fresh = saved && Date.now() - saved.at < 90 * 864e5;
      const now = {...touch, ...(ref ? {referrer: ref} : {}), landing_page: location.origin + location.pathname, at: Date.now()};
      if (!fresh) localStorage.setItem(STORE, JSON.stringify({first: now, last: now, at: Date.now()}));
      else if (Object.keys(touch).length || ref) localStorage.setItem(STORE, JSON.stringify({...saved, last: now}));
    } catch {}
  }
  function attribution() {
    let t = null;
    try { t = JSON.parse(localStorage.getItem(STORE) || 'null'); } catch {}
    const last = (t && t.last) || {};
    const first = (t && t.first) || {};
    const out = {};
    TOUCH_KEYS.forEach(k => { const v = last[k] || first[k]; if (v) out[k] = v; });
    const ref = last.referrer || first.referrer;
    if (ref) out.referrer = ref;
    out.landing_page = (first.landing_page || location.origin + location.pathname).slice(0, 2000);
    return out;
  }
  captureTouch();

  const forms = document.querySelectorAll('form[data-tf-inquiry]');
  if (!forms.length) return;

  /* ---------------- live form definition ---------------- */
  let loaded = null, loading = null;
  function tokenPayload(token) {
    const part = token.split('.')[0].replace(/-/g, '+').replace(/_/g, '/');
    return JSON.parse(atob(part.padEnd(Math.ceil(part.length / 4) * 4, '=')));
  }
  async function loadForm() {
    const res = await fetch(API + 'forms/' + SLUG, {credentials: 'omit', cache: 'no-store'});
    if (!res.ok) throw new Error('form_unavailable');
    const form = await res.json();
    const claim = tokenPayload(form.token);
    if (claim.ws !== WORKSPACE || claim.kind !== 'form') throw new Error('form_unavailable');
    const c = form.config || {};
    const published = (c.pro && c.pro.smsConsent) || c.consentText || '';
    if (c.requireCaptcha || c.consentRequired || ![NOTICE, NOTICE_DEFAULT].includes(published)) throw new Error('form_unavailable');
    const ids = new Set((c.fields || []).map(f => f.id));
    // a field the inbox insists on that this site never sends would refuse every inquiry
    const sent = new Set(['first_name', 'last_name', 'email', 'phone', 'message', 'source_page', ...Object.keys(LABELS)]);
    if ((c.fields || []).some(f => f.required && !sent.has(f.id))) throw new Error('form_unavailable');
    if (!ids.has('email') && !ids.has('phone')) throw new Error('form_unavailable');
    loaded = {form, at: Date.now(), notice: published};
    document.querySelectorAll('.tf-consent-text').forEach(el => { el.textContent = published; });
    return loaded;
  }
  function ensureForm() {
    if (loaded && Date.now() - loaded.at < MAX_AGE) return Promise.resolve(loaded);
    loading = loading || loadForm().finally(() => { loading = null; });
    return loading;
  }
  const warm = () => ensureForm().catch(() => {});
  if ('requestIdleCallback' in window) requestIdleCallback(warm, {timeout: 2500}); else setTimeout(warm, 1200);

  /* ---------------- helpers ---------------- */
  const uuid = () => (crypto.randomUUID ? crypto.randomUUID()
    : '10000000-1000-4000-8000-100000000000'.replace(/[018]/g, c => (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16)));
  const wait = ms => new Promise(r => setTimeout(r, ms));
  function phoneE164(value) {
    const v = value.trim();
    if (!v) return '';
    const digits = v.replace(/\D/g, '');
    if (v.startsWith('+') && digits.length >= 8 && digits.length <= 15) return '+' + digits;
    if (v.startsWith('00') && digits.length >= 10 && digits.length <= 17) return '+' + digits.slice(2);
    if (digits.length === 10) return '+1' + digits;
    if (digits.length === 11 && digits.startsWith('1')) return '+' + digits;
    return null;
  }
  function values(f) {
    const get = n => (f.elements[n] && f.elements[n].value || '').trim();
    const products = [...f.querySelectorAll('input[name="product"]:checked')].map(i => i.value);
    const typed = get('products');
    if (typed) products.push(typed);
    return {name: get('name'), company: get('company'), country: get('country'), email: get('email'),
      phone: get('phone'), products: products.join(', '), volume: get('volume'),
      destination: get('destination'), message: get('message'), website: get('website')};
  }
  function summary(v) {
    return [`Name: ${v.name}`, v.company && `Company: ${v.company}`, v.country && `Country: ${v.country}`,
      v.email && `Email: ${v.email}`, v.phone && `Phone / WhatsApp: ${v.phone}`,
      v.products && `Products: ${v.products}`, v.volume && `Volume: ${v.volume}`,
      v.destination && `Destination: ${v.destination}`, v.message && `\n${v.message}`].filter(Boolean).join('\n');
  }
  function answers(form, v, phone) {
    const fields = form.config.fields || [];
    const byId = Object.fromEntries(fields.map(f => [f.id, f]));
    const out = {};
    const extra = [];
    const put = (id, value) => {
      if (!value) return false;
      const f = byId[id];
      if (!f) return false;
      if (f.type === 'select' && !(f.options || []).includes(value)) return false;
      out[id] = value.slice(0, 2000);
      return true;
    };
    const parts = v.name.split(/\s+/);
    if (byId.last_name && parts.length > 1) { put('first_name', parts[0]); put('last_name', parts.slice(1).join(' ')); }
    else put('first_name', v.name);
    put('email', v.email);
    put('phone', phone);
    Object.keys(LABELS).forEach(k => { if (v[k] && !put(k, v[k])) extra.push(`${LABELS[k]}: ${v[k]}`); });
    const message = [extra.join('\n'), v.message].filter(Boolean).join('\n\n');
    if (message && !put('message', message)) throw new Error('form_unavailable');
    put('source_page', location.origin + location.pathname);
    return out;
  }
  async function send(state, v, phone) {
    for (let attempt = 0; ; attempt++) {
      const live = await ensureForm();
      const age = Date.now() - live.at;
      if (age < MIN_AGE) await wait(MIN_AGE - age);
      const res = await fetch(API + 'direct-submit', {
        method: 'POST', credentials: 'omit', headers: {'Content-Type': 'application/json'},
        signal: AbortSignal.timeout ? AbortSignal.timeout(45000) : undefined,
        body: JSON.stringify({token: live.form.token, key: state.key, answers: answers(live.form, v, phone),
          attribution: attribution(), smsConsent: !!phone, consent: !!phone, emailConsent: false,
          website: v.website, turnstileToken: ''})
      });
      if (res.ok) return res.json();
      let code = '';
      try { code = ((await res.json()).error || {}).code || ''; } catch {}
      if ((res.status === 409 || code === 'form_changed' || code === 'invalid_token') && attempt < 1) { loaded = null; continue; }
      const err = new Error(code || 'submit_failed'); err.code = code; err.status = res.status; throw err;
    }
  }

  /* ---------------- each form on the page ---------------- */
  forms.forEach(f => {
    const state = {key: uuid(), busy: false};
    const btn = f.querySelector('button[type="submit"]');
    const status = f.querySelector('.tf-status');
    const showError = (el, text) => {
      const box = el.closest('.tf-field');
      const msg = box && box.querySelector('.tf-err');
      el.setAttribute('aria-invalid', 'true');
      if (msg) msg.textContent = text;
    };
    const clearErrors = () => {
      f.querySelectorAll('[aria-invalid]').forEach(el => el.removeAttribute('aria-invalid'));
      f.querySelectorAll('.tf-err').forEach(el => { el.textContent = ''; });
      status.hidden = true; status.className = 'tf-status';
    };
    f.addEventListener('input', e => {
      if (e.target.getAttribute('aria-invalid')) {
        e.target.removeAttribute('aria-invalid');
        const msg = e.target.closest('.tf-field') && e.target.closest('.tf-field').querySelector('.tf-err');
        if (msg) msg.textContent = '';
      }
    });
    f.addEventListener('focusin', warm, {once: true});
    f.addEventListener('submit', async e => {
      e.preventDefault();
      if (state.busy) return;
      clearErrors();
      const v = values(f);
      const el = n => f.elements[n];
      let first = null;
      const fail = (n, text) => { showError(el(n), text); first = first || el(n); };
      if (!v.name) fail('name', 'Please enter your name.');
      if (el('company') && el('company').required && !v.company) fail('company', 'Please enter your company.');
      if (!v.email) fail('email', 'Please enter your email so we can send the quotation.');
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.email)) fail('email', 'Check the email address, for example name@company.com.');
      const phone = phoneE164(v.phone);
      if (phone === null) fail('phone', 'Add your country code, starting with + (for example +44 20 7946 0000).');
      if (first) { first.focus(); return; }

      state.busy = true;
      btn.disabled = true;
      btn.setAttribute('aria-busy', 'true');
      f.classList.add('is-sending');
      try {
        await send(state, v, phone);
        const done = f.parentElement.querySelector('.tf-done');
        done.querySelector('.tf-done-name').textContent = v.name.split(/\s+/)[0];
        f.hidden = true;
        done.hidden = false;
        done.focus();
      } catch (err) {
        if (err.code === 'invalid_phone') {
          showError(el('phone'), 'That number could not be used. Include the country code, starting with +.');
          el('phone').focus();
        } else if (err.code === 'invalid_email') {
          showError(el('email'), 'Check the email address, for example name@company.com.');
          el('email').focus();
        } else {
          const text = encodeURIComponent('Hi Terra Fresca, I sent an inquiry on your website:\n\n' + summary(v));
          const call = callNumber();
          status.className = 'tf-status is-error';
          status.innerHTML = '<p><b>We couldn’t send that from here.</b> Your details are still in the form. ' +
            'Send them to the trade desk directly instead:</p><p class="tf-alt">' +
            `<a class="tf-alt-btn" href="tel:${call.tel}">Call ${call.text}</a>` +
            `<a class="tf-alt-btn" href="mailto:${EMAIL}?subject=${encodeURIComponent('Trade inquiry' + (v.company ? ' — ' + v.company : ''))}&body=${text}">Send by email</a></p>`;
          status.hidden = false;
          status.focus();
        }
      } finally {
        state.busy = false;
        btn.disabled = false;
        btn.removeAttribute('aria-busy');
        f.classList.remove('is-sending');
      }
    });
  });
})();
