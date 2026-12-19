'use strict';
const status = document.querySelector('#access');
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function render(config) {
  document.body.className = config.theme;
  document.title = config.name + ' | Creator collaborations';
  const root = document.querySelector('main');
  const top = el('header', null, 'hero');
  top.append(el('p', config.name, 'brand'),el('p', 'CREATOR COLLABORATIONS', 'eyebrow'),el('h1', config.headline),el('p', config.intro, 'intro'));
  function asset(file) {
    return typeof file === 'string' && /^(?:(?:mens|womens)_jewelry_[\w-]+|newarrival-na-[wm][0-9]+-[0-9]+)\.(png|jpg)$/i.test(file)
      ? '../../images/' + file : '';
  }
  function gallerySection(title, entries) {
    const section = el('section');
    section.append(el('h2', title));
    const products = el('div', null, 'products');
    for (const [name, file, angles = []] of entries) {
      const url = asset(file);
      if (!url) continue;
      const fig = el('figure');
      const img = el('img');
      img.src = url;
      img.alt = name;
      img.loading = 'lazy';
      img.decoding = 'async';
      fig.append(img,el('figcaption',name));
      const alternatives = [file,...angles].map(asset).filter(Boolean);
      if (alternatives.length > 1) {
        const nav = el('div',null,'photo-angles');
        for (const [i, altURL] of alternatives.entries()) {
          const button = el('button',String(i + 1));
          button.type='button';
          button.setAttribute('aria-label',name+' photo '+(i+1));
          button.addEventListener('click', () => { img.src = altURL; img.alt = name+' (photo '+(i+1)+')'; });
          nav.append(button);
        }
        fig.append(nav);
      }
      products.append(fig);
    }
    section.append(products);
    return section;
  }
  const gallery = gallerySection('Pieces to style', config.products);
  const newGallery = gallerySection('New arrivals', config.newArrivals || []);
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
  root.replaceChildren(top, ...(config.newArrivals?.length ? [newGallery] : []), next, contact, gallery);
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
  render(JSON.parse(new TextDecoder().decode(plain)));
}
unlock().catch(() => { status.textContent = 'This invitation could not be opened. Ask the sender for the full link.'; });