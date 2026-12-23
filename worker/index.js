/* Terra Fresca — country phone number.
 *
 * The site is static. Every page ships the US number in its HTML, so it works with
 * JavaScript off and for crawlers. For visitors Cloudflare places in Canada, this
 * Worker swaps the number on the way out with HTMLRewriter. The country comes from
 * Cloudflare's own request.cf.country: no third-party lookups, no cookies, nothing stored.
 *
 * Only call numbers exist here. UK and Brazil are not added until they are registered.
 */
export const PHONES = {
  US: {tel: '+17546636543', display: '+1 754-663-6543'},
  CA: {tel: '+16722060123', display: '+1 672-206-0123'},
};

export function phoneFor(country) {
  return String(country || '').toUpperCase() === 'CA' ? PHONES.CA : PHONES.US;
}

export function countryOf(request) {
  return (request.cf && request.cf.country) || request.headers.get('CF-IPCountry') || '';
}

export function localize(response, phone) {
  if (phone === PHONES.US) return response;
  const type = response.headers.get('content-type') || '';
  if (!type.includes('text/html')) return response;
  // <noscript> content reaches HTMLRewriter as raw text, not elements: buffer it and swap as text.
  let raw = '';
  const out = new HTMLRewriter()
    .on(`a[href="tel:${PHONES.US.tel}"]`, {element: el => el.setAttribute('href', `tel:${phone.tel}`)})
    .on('[data-tf-phone]', {element: el => el.setInnerContent(phone.display)})
    .on('noscript', {text(chunk) {
      raw += chunk.text;
      if (!chunk.lastInTextNode) return chunk.remove();
      chunk.replace(raw.replaceAll(PHONES.US.tel, phone.tel).replaceAll(PHONES.US.display, phone.display), {html: true});
      raw = '';
    }})
    .transform(response);
  const headers = new Headers(out.headers);
  headers.delete('etag'); // the body differs from the stored asset
  headers.set('vary', 'cf-ipcountry');
  return new Response(out.body, {status: out.status, statusText: out.statusText, headers});
}

export default {
  async fetch(request, env) {
    const phone = phoneFor(countryOf(request));
    if (phone === PHONES.US) return env.ASSETS.fetch(request);
    // Never answer a Canadian visitor with a cached US copy (304 against the US ETag).
    const headers = new Headers(request.headers);
    headers.delete('if-none-match');
    headers.delete('if-modified-since');
    return localize(await env.ASSETS.fetch(new Request(request, {headers})), phone);
  },
};
