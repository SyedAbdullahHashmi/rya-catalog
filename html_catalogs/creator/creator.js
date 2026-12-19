'use strict';
const status = document.querySelector('#access');
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function render(config, prices) {
  document.body.className = config.theme;
  document.title = config.name + ' | Creator collaborations';
  const root = document.querySelector('main');
  const top = el('header', null, 'hero');
  top.append(el('p', config.name, 'brand'),el('p', 'CREATOR COLLABORATIONS', 'eyebrow'),el('h1', config.headline),el('p', config.intro, 'intro'));
  function asset(file) {
    return typeof file === 'string' && /^(?:(?:mens|womens)_jewelry_[\w-]+|newarrival-na-[wm][0-9]+-[0-9]+)\.(png|jpg)$/i.test(file)
      ? '../../images/' + file : '';
  }
  const viewer = el('dialog', null, 'image-viewer');
  viewer.setAttribute('aria-label', 'Full-size product photo');
  const close = el('button', '×', 'viewer-close');
  close.type = 'button';
  close.autofocus = true;
  close.setAttribute('aria-label', 'Close full-size photo');
  const frame = el('figure');
  const photo = el('img');
  const caption = el('figcaption');
  const controls = el('div', null, 'viewer-angles');
  const prev = el('button', '←');
  const nextPhoto = el('button', '→');
  for (const [button, label] of [[prev, 'Previous product photo'], [nextPhoto, 'Next product photo']]) {
    button.type = 'button';
    button.setAttribute('aria-label', label);
  }
  const counter = el('span');
  counter.setAttribute('aria-live', 'polite');
  controls.append(prev, counter, nextPhoto);
  const original = el('a', 'Open original image ↗');
  original.target = '_blank';
  original.rel = 'noopener noreferrer';
  frame.append(photo, caption, controls, original);
  viewer.append(close, frame);
  let active = [], index = 0, opener;
  function draw() {
    photo.src = active[index];
    original.href = photo.src;
    counter.textContent = (index + 1) + ' / ' + active.length;
  }
  function move(delta) {
    if (active.length < 2) return;
    index = (index + delta + active.length) % active.length;
    draw();
  }
  prev.addEventListener('click', () => move(-1));
  nextPhoto.addEventListener('click', () => move(1));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      move(event.key === 'ArrowLeft' ? -1 : 1);
    }
  });
  close.addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', event => {
    if (event.target === viewer || event.target === frame) viewer.close();
  });
  viewer.addEventListener('close', () => { photo.removeAttribute('src'); opener?.focus(); });
  const seen = new Set();
  function gallerySection(title, entries) {
    const section = el('section');
    section.append(el('h2', title));
    const products = el('div', null, 'products');
    for (const [name, file, angles = [], sku] of entries) {
      const urls = [...new Set([file,...angles].map(asset).filter(Boolean))];
      const key = sku || name;
      if (!urls.length || seen.has(key)) continue;
      seen.add(key);
      const fig = el('figure');
      const img = el('img');
      img.src = urls[0];
      img.alt = name;
      img.loading = 'lazy';
      img.decoding = 'async';
      const zoom = el('button', null, 'image-zoom');
      zoom.type = 'button';
      zoom.setAttribute('aria-label', 'View full-size photo: ' + name);
      zoom.append(img);
      zoom.addEventListener('click', () => {
        opener = zoom;
        active = urls;
        index = 0;
        photo.alt = caption.textContent = name;
        controls.hidden = active.length < 2;
        draw();
        viewer.showModal();
      });
      const label = el('figcaption', name);
      const price = Object.hasOwn(prices, sku) && typeof prices[sku] === 'string' ? prices[sku] : '';
      label.append(el('span', price || 'Price not listed', 'product-price' + (price ? '' : ' unpriced')));
      fig.append(zoom, label);
      products.append(fig);
    }
    section.append(products);
    return section;
  }
  const newGallery = gallerySection('New arrivals', config.newArrivals || []);
  const gallery = gallerySection('Pieces to style', config.products);
  const next = el('section');
  next.append(el('h2', 'A few ideas to make your own'));
  const ideas = el('ul', null, 'ideas');
  for (const [title, detail] of config.ideas) {
    const item = el('li');
    item.append(el('h3',title),el('p',detail));
    ideas.append(item);
  }
  next.append(ideas);
  const contact = el('section',null,'contact');
  const link = el('a','Discuss a collaboration on WhatsApp','button');
  link.href = 'https://wa.me/919818612960?text=' + encodeURIComponent(config.cta);
  link.rel = 'noreferrer noopener';
  contact.append(el('h2','Have an idea?'),el('p','Share your profile and the look or format you have in mind.'),link);
  root.replaceChildren(top, ...(config.newArrivals?.length ? [newGallery] : []), next, contact, gallery, viewer);
}
async function unlock() {
  const token = window.location.hash.slice(1);
  if (!token) return;
  if (!/^[\w-]{43}$/.test(token)) throw new Error('Invalid link');
  const bytes = Uint8Array.from(atob(token.replace(/-/g, '+').replace(/_/g, '/') + '='), ch => ch.charCodeAt(0));
  const file = await fetch('page.bin', {credentials:'same-origin', redirect:'error', referrerPolicy:'no-referrer'});
  if (!file.ok) throw new Error('Unable to open invitation');
  const payload = new Uint8Array(await file.arrayBuffer());
  const key = await crypto.subtle.importKey('raw', bytes, 'AES-GCM', false, ['decrypt']);
  const plain = await crypto.subtle.decrypt({name:'AES-GCM',iv:payload.slice(0,12)}, key, payload.slice(12));
  let prices = {};
  try {
    const response = await fetch('prices.json', {cache:'no-cache', credentials:'same-origin', redirect:'error'});
    if (response.ok) prices = (await response.json()) || {};
  } catch { /* Keep the catalog usable if pricing is unavailable. */ }
  render(JSON.parse(new TextDecoder().decode(plain)), prices);
}
unlock().catch(() => { status.textContent = 'This invitation could not be opened. Ask the sender for the full link.'; });