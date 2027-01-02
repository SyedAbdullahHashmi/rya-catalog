#!/usr/bin/env python3
"""Build all 4 HTML catalogs from the JSON files — RYRA & CO. style.

Matching the RYRA & CO. CATALOGUE - STORES.pdf reference design:
- Warm golden beige background (#edd3a8)
- Deep warm brown text (#2f2115)
- Gold accent lines (#d5ac55)
- Serif product names, sans-serif headers/prices
- Thin product cards on warm ivory (#fdf2de)
- Section headers with gold underline accent
- RYRA & CO. wordmark with gold dot logo mark
"""
import hashlib
import html
import json
import os
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATA_DIR = os.path.join(BASE_DIR, "catalogs")
IMG_DIR = os.path.join(BASE_DIR, "images")
OUT_DIR = os.path.join(BASE_DIR, "html_catalogs")
os.makedirs(OUT_DIR, exist_ok=True)

CATALOG_FILES = [
    ("mens_jewelry",   "catalog_mens_jewelry.html"),
    ("womens_jewelry", "catalog_womens_jewelry.html"),
    ("womens_clutches","catalog_womens_clutches.html"),
]

# RYRA & CO. PDF-reference colour palette
BG             = "#edd3a8"   # warm golden beige background
TEXT           = "#2f2115"   # deep warm brown — primary text
TEXT_MUTED     = "#604622"   # muted brown — product names (serif)
TEXT_SECONDARY = "#4a3720"   # secondary dark brown — prices, section sub
GOLD           = "#d5ac55"   # gold accent — lines, logo dot, hover
GOLD_LIGHT     = "#e8c98a"   # lighter gold — subtle accents
CARD_BG        = "#fdf2de"   # warm ivory — product card background
BORDER         = "#c9b896"   # warm tan — card borders, dividers
BORDER_LIGHT  = "#e0ceaa"   # lighter tan — subtle borders
WHITE          = "#ffffff"
SECTION_BG    = "#f5e6c8"   # slightly lighter beige for section header area


def ryra_css():
    return """
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}

        body {{
            font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
            color: {text};
            background: {bg};
            padding: 0;
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
        }}

        .page {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 32px 40px;
        }}

        .brand-strip {{
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            padding: 18px 0 14px;
            border-bottom: 1.5px solid {gold};
            margin-bottom: 24px;
        }}
        .brand-mark {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .brand-icon {{
            width: 20px;
            height: 20px;
            border: 2px solid {gold};
            border-radius: 50%;
            position: relative;
            flex-shrink: 0;
        }}
        .brand-icon::after {{
            content: "";
            position: absolute;
            top: 50%;
            left: 50%;
            width: 7px;
            height: 7px;
            background: {gold};
            border-radius: 50%;
            transform: translate(-50%, -50%);
        }}
        .brand-name {{
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.25em;
            text-transform: uppercase;
            color: {text};
        }}
        .brand-contact {{
            font-size: 0.7rem;
            color: {text2};
            text-align: right;
            line-height: 1.4;
        }}

        .section-header {{
            margin-bottom: 24px;
            padding-bottom: 16px;
        }}
        .section-title {{
            font-family: Georgia, "Times New Roman", serif;
            font-size: 2rem;
            font-weight: 700;
            color: {text};
            letter-spacing: -0.01em;
            margin-bottom: 4px;
            line-height: 1.15;
        }}
        .section-sub {{
            font-size: 0.75rem;
            font-weight: 600;
            color: {gold};
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }}

        .category-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 24px;
            padding-bottom: 16px;
            border-bottom: 1px solid {borderlight};
        }}
        .category-btn {{
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            text-transform: uppercase;
            color: {text};
            background: {cardbg};
            border: 1px solid {border};
            border-radius: 20px;
            padding: 6px 14px;
            cursor: pointer;
            transition: all 0.15s ease;
            text-decoration: none;
            display: inline-block;
        }}
        .category-btn:hover {{
            background: {text};
            color: {cardbg};
            border-color: {text};
        }}
        .category-btn.active {{
            background: {text};
            color: {cardbg};
            border-color: {text};
        }}
        .category-count {{
            display: inline-block;
            margin-left: 4px;
            font-size: 0.68rem;
            color: {cardbg};
            font-weight: 600;
        }}

        .grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 14px;
        }}

        .product-card {{
            background: {cardbg};
            border: 1px solid {border};
            border-radius: 1px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            break-inside: avoid;
            page-break-inside: avoid;
            scroll-margin-top: 20px;
        }}
        .card-image {{
            background: {white};
            width: 100%;
            height: 320px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            border-bottom: 1px solid {border};
            cursor: zoom-in;
        }}
        .product-image {{
            width: 100%;
            height: 320px;
            object-fit: contain;
            display: block;
            transition: transform 0.25s ease;
        }}
        .product-image:hover {{
            transform: scale(1.6);
            cursor: zoom-in;
        }}
        .product-image-placeholder {{
            font-size: 2.2rem;
            color: {border};
            font-weight: 300;
        }}
        .product-image-missing {{
            font-size: 0.7rem;
            color: {border};
            padding: 10px;
            text-align: center;
        }}
        .card-body {{
            padding: 12px 14px 16px;
            flex: 1;
        }}
        .card-category {{
            font-size: 0.65rem;
            font-weight: 600;
            color: {text2};
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 3px;
        }}
        .card-name {{
            font-family: Georgia, "Times New Roman", serif;
            font-size: 0.92rem;
            font-weight: 400;
            color: {textmuted};
            margin-bottom: 5px;
            line-height: 1.35;
            white-space: pre-wrap;
            word-break: break-word;
        }}
        .card-price {{
            font-size: 0.88rem;
            font-weight: 700;
            color: {text};
            letter-spacing: 0.02em;
            white-space: nowrap;
        }}
        .card-price-oos {{
            color: {text2};
            text-decoration: line-through;
            font-weight: 400;
        }}
        .oos-badge {{
            display: inline-block;
            margin-top: 5px;
            padding: 2px 8px;
            font-size: 0.62rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #fff;
            background: #c62828;
            border-radius: 3px;
        }}
        .bs-badge {{
            display: inline-block;
            margin-top: 5px;
            padding: 2px 8px;
            font-size: 0.62rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #1a1a1a;
            background: #f5c518;
            border-radius: 3px;
        }}

        .product-card-oos .card-image {{
            opacity: 0.6;
        }}

        /* ---- price slider ---- */
        .price-filter-bar {{
            margin-bottom: 20px;
            padding: 12px 16px;
            background: {white};
            border: 1px solid {border};
            border-radius: 6px;
        }}
        .price-filter-row {{
            display: flex;
            align-items: center;
            gap: 14px;
        }}
        .price-filter-label {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {text2};
            white-space: nowrap;
        }}
        .price-slider-wrap {{
            flex: 1;
            position: relative;
            height: 28px;
            display: flex;
            align-items: center;
        }}
        .price-slider {{
            -webkit-appearance: none;
            appearance: none;
            width: 100%;
            height: 4px;
            background: {borderlight};
            border-radius: 2px;
            outline: none;
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            z-index: 2;
        }}
        .price-slider::-webkit-slider-thumb {{
            -webkit-appearance: none;
            appearance: none;
            width: 18px;
            height: 18px;
            background: {gold};
            border: 2px solid {white};
            border-radius: 50%;
            cursor: pointer;
            position: relative;
            z-index: 3;
            box-shadow: 0 1px 3px rgba(0,0,0,0.2);
            transition: transform 0.1s ease;
        }}
        .price-slider::-webkit-slider-thumb:hover {{
            transform: scale(1.15);
        }}
        .price-slider::-moz-range-thumb {{
            width: 18px;
            height: 18px;
            background: {gold};
            border: 2px solid {white};
            border-radius: 50%;
            cursor: pointer;
            box-shadow: 0 1px 3px rgba(0,0,0,0.2);
        }}
        .price-slider::-moz-range-track {{
            height: 4px;
            background: {borderlight};
            border-radius: 2px;
        }}
        .price-filter-value {{
            font-size: 0.82rem;
            font-weight: 700;
            color: {text};
            white-space: nowrap;
            min-width: 70px;
            text-align: right;
        }}
        .price-filter-count {{
            font-size: 0.72rem;
            color: {text2};
            margin-left: auto;
        }}

        .empty-state {{
            grid-column: 1 / -1;
            text-align: center;
            padding: 56px 20px;
            color: {text2};
            font-size: 0.85rem;
        }}

        .catalog-footer {{
            margin-top: 36px;
            padding-top: 14px;
            border-top: 1px solid {border};
            font-size: 0.68rem;
            color: {text2};
            text-align: center;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }}

        @media (max-width: 960px) {{
            .grid {{ grid-template-columns: repeat(2, 1fr); gap: 14px; }}
            .card-image {{ height: 260px; }}
            .product-image {{ height: 260px; }}
            .page {{ padding: 0 20px 32px; }}
            .section-title {{ font-size: 1.6rem; }}
        }}
        @media (max-width: 560px) {{
            .grid {{ grid-template-columns: 1fr; gap: 12px; }}
            .card-image {{ height: 280px; }}
            .product-image {{ height: 280px; }}
            .brand-strip {{ flex-direction: column; align-items: flex-start; gap: 6px; }}
            .brand-contact {{ text-align: left; }}
            .section-title {{ font-size: 1.3rem; }}
            .page {{ padding: 0 14px 24px; }}
        }}
        @media print {{
            body {{ background: {white}; }}
            .page {{ max-width: 100%; padding: 20px; }}
            .product-card {{
                box-shadow: none;
                border: 1px solid #bbb;
                break-inside: avoid;
                page-break-inside: avoid;
            }}
            .card-image {{ border-bottom: 1px solid #bbb; }}
            .brand-strip {{ border-bottom: 1px solid #bbb; }}
            .catalog-footer {{ border-top: 1px solid #bbb; }}
            .category-bar {{ display: none; }}
            .section-title {{ font-size: 1.4rem; }}
            .section-sub {{ color: {text}; }}
        }}
    """.format(
        text=TEXT, bg=BG, gold=GOLD, text2=TEXT_SECONDARY,
        border=BORDER, borderlight=BORDER_LIGHT, cardbg=CARD_BG,
        white=WHITE, textmuted=TEXT_MUTED
    )

def image_viewer():
    return """
    <style>
      .image-zoom { display:block; width:100%; padding:0; border:0; background:transparent; cursor:zoom-in; }
      .image-zoom:focus-visible { outline:3px solid #604622; outline-offset:-4px; }
      #image-viewer { inset:0; margin:0; width:100vw; height:100vh; height:100dvh;
        max-width:none; max-height:none; padding:0; border:0; color:white;
        background:rgba(15,15,15,.96); }
      #image-viewer::backdrop { background:rgba(0,0,0,.8); }
      #image-viewer[open] { display:flex; align-items:center; justify-content:center; }
      #image-viewer figure { margin:0; width:100%; height:100%; padding:76px 24px 24px;
        display:flex; flex-direction:column; align-items:center; justify-content:center; gap:16px; }
      #viewer-image { display:block; width:auto; height:auto; max-width:100%; max-height:calc(100vh - 160px);
        max-height:calc(100dvh - 160px); object-fit:contain; }
      #viewer-caption { text-align:center; font-size:14px; line-height:1.5; }
      #viewer-close { position:absolute; top:16px; right:16px; min-width:48px; min-height:48px;
        border:1px solid #aaa; border-radius:50%; background:#222; color:white; font-size:28px; cursor:pointer; }
      #viewer-original { color:white; font-size:12px; text-underline-offset:4px; }
      #viewer-angles { display:flex; align-items:center; justify-content:center; gap:12px; }
      #viewer-angles[hidden] { display:none; }
      #viewer-angles button { min-width:44px; min-height:44px; border:1px solid #aaa;
        color:white; background:#222; border-radius:8px; cursor:pointer; }
      #viewer-angles-status { font-size:13px; }
      #viewer-image { max-height:calc(100vh - 235px); max-height:calc(100dvh - 235px); }
      .new-badge { color:#604622; font-size:.68rem; font-weight:bold; letter-spacing:.08em; }
      @media print { #image-viewer { display:none !important; } }
    </style>
    <dialog id="image-viewer" aria-label="Full-size product photo">
      <button id="viewer-close" type="button" aria-label="Close full-size photo" autofocus>&times;</button>
      <figure>
        <img id="viewer-image" alt="">
        <figcaption id="viewer-caption"></figcaption>
        <div id="viewer-angles" hidden>
          <button id="viewer-prev" type="button" aria-label="Previous product photo">&larr;</button>
          <span id="viewer-angles-status" aria-live="polite"></span>
          <button id="viewer-next" type="button" aria-label="Next product photo">&rarr;</button>
        </div>
        <a id="viewer-original" target="_blank" rel="noopener">Open original image ↗</a>
      </figure>
    </dialog>
    <script>
    (function() {
      var viewer = document.getElementById('image-viewer');
      var photo = document.getElementById('viewer-image');
      var previousOverflow = '';
      var angles = document.getElementById('viewer-angles');
      var images = [];
      var photoIndex = 0;
      function showPhoto() {
        photo.src = images[photoIndex];
        document.getElementById('viewer-original').href = photo.src;
        document.getElementById('viewer-angles-status').textContent = (photoIndex + 1) + ' / ' + images.length;
      }
      function movePhoto(by) {
        if (images.length < 2) return;
        photoIndex = (photoIndex + by + images.length) % images.length;
        showPhoto();
      }
      document.getElementById('viewer-prev').addEventListener('click', function() { movePhoto(-1); });
      document.getElementById('viewer-next').addEventListener('click', function() { movePhoto(1); });
      viewer.addEventListener('keydown', function(e) {
        if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
          e.preventDefault(); movePhoto(e.key === 'ArrowLeft' ? -1 : 1);
        }
      });
      document.querySelectorAll('.image-zoom').forEach(function(button) {
        button.addEventListener('click', function() {
          var image = button.querySelector('img');
          var others = JSON.parse(button.getAttribute('data-photos') || '[]');
          images = [image.currentSrc || image.src].concat(others);
          photoIndex = 0;
          angles.hidden = images.length < 2;
          photo.alt = image.alt;
          document.getElementById('viewer-caption').textContent = image.alt;
          showPhoto();
          previousOverflow = document.body.style.overflow;
          viewer.showModal();
          document.body.style.overflow = 'hidden';
        });
      });
      document.getElementById('viewer-close').addEventListener('click', function() { viewer.close(); });
      viewer.addEventListener('click', function(event) {
        if (event.target === viewer || event.target === viewer.querySelector('figure')) viewer.close();
      });
      viewer.addEventListener('close', function() {
        document.body.style.overflow = previousOverflow;
        photo.removeAttribute('src');
      });
    })();
    </script>
    """


def build_one(catalog_name, json_path, output_path):
    with open(json_path, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    catalog_title = catalog.get("name", catalog_name.replace("_", " ").title())
    # Keep source products available to all other consumers (including creator pricing).
    # These out-of-stock items are hidden only from the public men's jewellery page.
    indexed_products = list(enumerate(catalog.get("products", []), 1))
    if catalog_name == "mens_jewelry":
        hidden_cards = {
            ("RS100", "Scream Mask Necklace"),
            ("RS100", "vandal Silver Cuban necklace"),
            ("RS100", "Obsidian Thorn Necklace"),
            ("RY100", "Reaper Skull Axe Necklace"),
            ("RS100", "Silver Titan Thin Chain"),
        }
        indexed_products = [
            (i, p) for i, p in indexed_products
            if (p.get("sku"), p.get("name")) not in hidden_cards
        ]
    products = [p for _, p in indexed_products]

    # Build category list: preserve order of first appearance
    seen = set()
    categories = []
    for p in products:
        cat = (p.get("category") or "Other").strip() or "Other"
        if cat not in seen:
            seen.add(cat)
            categories.append(cat)

    out_img_dir = os.path.join(OUT_DIR, "images")
    os.makedirs(out_img_dir, exist_ok=True)

    cards = []
    new_cards = []
    for i, p in indexed_products:
        image_src = (p.get("image") or "").strip()
        name = p.get("name", "").strip()
        price = p.get("price", "").strip()
        category = (p.get("category") or "Other").strip() or "Other"

        if image_src.startswith("http"):
            img_tag = f'<img class="product-image" src="{html.escape(image_src)}" alt="{html.escape(name)}">'
        elif image_src:
            ext = os.path.splitext(image_src)[1].lower() or ".jpg"
            local_name = f"{catalog_name}_{i}_{hashlib.sha1(image_src.encode()).hexdigest()[:6]}{ext}"
            src_path = os.path.join(BASE_DIR, image_src)
            if os.path.isfile(src_path):
                dst = os.path.join(out_img_dir, local_name)
                if not os.path.exists(dst):
                    shutil.copy2(src_path, dst)
                img_tag = f'<img class="product-image" src="images/{html.escape(local_name)}" alt="{html.escape(name)}">'
            else:
                img_tag = f'<div class="product-image-missing" title="Image not found: {html.escape(image_src)}">Image missing</div>'
        else:
            img_tag = '<div class="product-image-placeholder">+</div>'

        tags = p.get("tags") or []
        oos = "out_of_stock" in tags
        bs = "best_seller" in tags
        # Parse numeric price for filtering
        price_raw = (p.get("price") or "").strip()
        price_num = 0
        if price_raw.startswith("Rs."):
            try:
                price_num = int(price_raw[3:].replace(",", "").strip())
            except ValueError:
                price_num = 0
        is_new = "new_arrival" in tags
        extras = [u for u in p.get("photos", []) if isinstance(u, str) and u.startswith("https://syedabdullahhashmi.github.io/rya-catalog/html_catalogs/images/newarrival-")]
        extra_attr = html.escape(json.dumps(extras), quote=True)
        (new_cards if is_new else cards).append(f"""
        <div class="product-card{' product-card-oos' if oos else ''}" data-category="{html.escape(category.lower().replace(' ', '-'))}" data-price="{price_num}">
            <div class="card-image">{'<button type="button" class="image-zoom" data-photos="' + extra_attr + '" aria-label="View full-size photo: ' + html.escape(name, quote=True) + '">' + img_tag + '</button>' if img_tag.startswith('<img ') else img_tag}</div>
            <div class="card-body">
                <div class="card-category">{html.escape(category)}</div>
                <div class="card-name">{html.escape(name)}</div>
                <div class="card-price{' card-price-oos' if oos else ''}">{html.escape(price_raw)}</div>
                {'<div class="new-badge">NEW ARRIVAL</div>' if is_new else ''}
                {f'<div class="oos-badge">Out of Stock</div>' if oos else ''}
                {f'<div class="bs-badge">★ Best Seller</div>' if bs else ''}
            </div>
        </div>
        """)

    cards = new_cards + cards
    cards_html = "\n".join(cards) if cards else (
        '<div class="empty-state">No products yet.</div>'
    )

    # Build category buttons with counts
    cat_buttons = []
    for cat in categories:
        count = sum(1 for p in products if (p.get("category") or "Other").strip() == cat)
        cat_buttons.append(
            f'<a class="category-btn" href="#category-{html.escape(cat.lower().replace(" ", "-"))}">'
            f'{html.escape(cat)}<span class="category-count">{count}</span></a>'
        )
    cat_buttons_html = "\n            ".join(cat_buttons) if cat_buttons else (
        '<span class="category-btn" style="opacity:0.5;cursor:default;background:transparent;border-color:{BORDER};">No categories</span>'
    )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{html.escape(catalog_title)} — RYRA &amp; CO. Catalogue</title>
    <style>
{ryra_css()}
    </style>
</head>
<body>
    <div class="page">
        <div class="brand-strip">
            <div class="brand-mark">
                <span class="brand-icon" aria-hidden="true"></span>
                <span class="brand-name">RYRA &amp; CO.</span>
            </div>
            <div class="brand-contact">
                www.ryranco.com<br>
                @ryraco_
            </div>
        </div>

        <div class="section-header">
            <div class="section-title">{html.escape(catalog_title)}</div>
            <div class="section-sub">Catalog</div>
        </div>

        <div class="category-bar" id="category-bar">
            {cat_buttons_html}
        </div>

        <div class="price-filter-bar">
            <div class="price-filter-row">
                <span class="price-filter-label">Price:</span>
                <div class="price-slider-wrap">
                    <input type="range" class="price-slider" id="price-slider" min="0" max="5000" step="500" value="0">
                    <div class="price-slider-track"></div>
                </div>
                <span class="price-filter-value" id="price-filter-value">Rs. 0</span>
            </div>
            <div class="price-filter-count" id="price-filter-count"></div>
        </div>

        <div class="grid" id="product-grid">
            {cards_html}
        </div>

        <footer class="catalog-footer">
            {html.escape(catalog_title)} — RYRA &amp; CO. Catalogue
        </footer>
    </div>

    {image_viewer()}
    <script>
    (function() {{
        var bar = document.getElementById('category-bar');
        var grid = document.getElementById('product-grid');
        if (!bar || !grid) return;

        var allCards = grid.querySelectorAll('.product-card');
        var btns = bar.querySelectorAll('.category-btn');
        var activeCat = null;

        btns.forEach(function(btn) {{
            btn.addEventListener('click', function(e) {{
                e.preventDefault();
                var target = btn.getAttribute('href');
                if (!target) return;
                var cat = target.replace('#category-', '').replace(/-/g, ' ');

                if (activeCat === cat) {{
                    activeCat = null;
                    allCards.forEach(function(c) {{ c.style.display = ''; }});
                    btns.forEach(function(b) {{ b.classList.remove('active'); }});
                    return;
                }}

                activeCat = cat;
                allCards.forEach(function(c) {{
                    var cCat = (c.getAttribute('data-category') || '').replace(/-/g, ' ');
                    c.style.display = (cCat === cat) ? '' : 'none';
                }});
                btns.forEach(function(b) {{ b.classList.remove('active'); }});
                btn.classList.add('active');
            }});
        }});

        // ---- Price slider filter ----
        var slider = document.getElementById('price-slider');
        var sliderValue = document.getElementById('price-filter-value');
        var priceCount = document.getElementById('price-filter-count');
        var allCards = grid.querySelectorAll('.product-card');
        var totalCards = allCards.length;

        function applyPriceFilter() {{
            var minPrice = parseInt(slider.value, 10) || 0;
            sliderValue.textContent = 'Rs. ' + minPrice;

            var visible = 0;
            allCards.forEach(function(c) {{
                var p = parseInt(c.getAttribute('data-price'), 10) || 0;
                var show = p >= minPrice;
                c.style.display = show ? '' : 'none';
                if (show) visible++;
            }});

            if (priceCount) {{
                priceCount.textContent = visible + ' of ' + totalCards + ' shown';
            }}
        }}

        slider.addEventListener('input', applyPriceFilter);
    }})();
    </script>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Built: {output_path}  ({len(products)} products, {len(categories)} categories)")


def build_creator_prices(catalogs_dir=CATA_DIR, out_dir=OUT_DIR):
    """Publish only prices already shown by the public catalog, never invite data."""
    for brand, catalog_name in (("ryra", "womens_jewelry"), ("rstreet", "mens_jewelry")):
        with open(os.path.join(catalogs_dir, catalog_name + ".json"), encoding="utf-8") as source:
            products = json.load(source)["products"]
        prices = {
            product["sku"]: product["price"].strip()
            for product in products
            if product.get("sku") and isinstance(product.get("price"), str) and product["price"].strip()
        }
        # Old encrypted creator invitations reference former catalog SKU IDs.
        # Keep their price lookup usable without changing invitation keys or photos.
        for product in products:
            legacy = product.get("legacy_sku")
            sku = product.get("sku")
            if isinstance(legacy, str) and legacy and sku in prices:
                prices.setdefault(legacy, prices[sku])
        directory = os.path.join(out_dir, "creator", brand)
        os.makedirs(directory, exist_ok=True)
        with open(os.path.join(directory, "prices.json"), "w", encoding="utf-8") as target:
            json.dump(prices, target, ensure_ascii=False, sort_keys=True)


def main():
    for catalog_name, html_name in CATALOG_FILES:
        json_path = os.path.join(CATA_DIR, f"{catalog_name}.json")
        if not os.path.isfile(json_path):
            print(f"Skip (missing {json_path})")
            continue
        output_path = os.path.join(OUT_DIR, html_name)
        build_one(catalog_name, json_path, output_path)
    print(f"\nAll catalogs built into: {OUT_DIR}")

    build_creator_prices()

    # Also build the brand video pages (reels grid, Buffer media source)
    import build_videos
    build_videos.main()


if __name__ == "__main__":
    main()
