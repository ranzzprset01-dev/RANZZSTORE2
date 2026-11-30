import html
from datetime import date, datetime

import pandas as pd
import streamlit as st

import printer_l3210

# ---------------------------------------------------------
# KONFIGURASI WARNA & FOTO AKURAT PER KATEGORI DAN PRODUK
# ---------------------------------------------------------
CATEGORY_PHOTOS = {
    "Makanan & Minuman": "photo-1509042239860-f550ce710b93",
    "Sembako": "photo-1542838132-92c53300491e",
    "Fashion": "photo-1489987707025-afc232f7ea0f",
    "Elektronik": "photo-1519389950473-47ba0277781c",
    "Perawatan": "photo-1556229010-6c3f2c9ca5f8",
}

# Tema warna Red Noir + aksen elegan untuk setiap kategori produk
CATEGORY_THEME = {
    "Makanan & Minuman": {
        "grad": "linear-gradient(135deg, #ef233c, #b91c1c)",
        "glow": "rgba(239, 35, 60, 0.32)",
        "badge_bg": "rgba(239, 35, 60, 0.14)",
        "badge_tx": "#ef233c",
        "icon": "☕",
    },
    "Sembako": {
        "grad": "linear-gradient(135deg, #f59e0b, #ef233c)",
        "glow": "rgba(245, 158, 11, 0.28)",
        "badge_bg": "rgba(250, 204, 21, 0.12)",
        "badge_tx": "#facc15",
        "icon": "🌾",
    },
    "Fashion": {
        "grad": "linear-gradient(135deg, #fb7185, #ef233c)",
        "glow": "rgba(251, 113, 133, 0.30)",
        "badge_bg": "rgba(251, 113, 133, 0.14)",
        "badge_tx": "#fb7185",
        "icon": "👕",
    },
    "Elektronik": {
        "grad": "linear-gradient(135deg, #60a5fa, #3b82f6)",
        "glow": "rgba(96, 165, 250, 0.30)",
        "badge_bg": "rgba(96, 165, 250, 0.14)",
        "badge_tx": "#60a5fa",
        "icon": "⚡",
    },
    "Perawatan": {
        "grad": "linear-gradient(135deg, #c084fc, #a855f7)",
        "glow": "rgba(192, 132, 252, 0.30)",
        "badge_bg": "rgba(192, 132, 252, 0.14)",
        "badge_tx": "#c084fc",
        "icon": "✨",
    },
}

# Foto khusus akurat untuk setiap produk
PRODUCT_PHOTOS = {
    "kopi-susu": "photo-1509042239860-f550ce710b93",      # Espresso / Coffee latte cup
    "matcha": "photo-1515823064-d6e0c04616a7",         # Matcha latte green tea
    "croissant": "photo-1555507036-ab1f4038808a",      # Fresh butter croissant
    "roti-cokelat": "photo-1509440159596-0249088772ff",   # Artisan chocolate bakery bread
    "air-mineral": "photo-1548839140-29a749e1cf4d",    # Clear mineral water
    "jus-jeruk": "photo-1600271886742-f049cd451bba",      # Fresh orange juice glass
    "beras": "photo-1586201375761-838650e01c8b",          # White rice grains
    "minyak": "photo-1474979266404-7eaacbcd87c5",         # Golden cooking oil bottle
    "gula": "photo-1558642452-9d2a7deb7f62",           # Sugar crystals / jar
    "telur": "photo-1506976785307-8732e854ad03",          # Fresh brown eggs
    "mi-instan": "photo-1612929633738-8fe44f7ec841",      # Instant noodles bowl
    "susu": "photo-1563636619-e9143da7973b",           # Milk bottle & glass
    "kaos": "photo-1521572163474-6864f9cf17ab",           # Cotton t-shirt
    "totebag": "photo-1590874103328-eac38a683ce7",        # Canvas tote bag
    "topi": "photo-1588850561407-ed78c282e89b",           # Casual cap
    "kaos-kaki": "photo-1586350977771-b3b0abd50c82",      # Cotton socks
    "earbuds": "photo-1590658268037-6bf12165a8df",        # Wireless earbuds
    "charger": "photo-1583863788434-e58a66b1b0b6",        # USB-C charger adapter
    "mouse": "photo-1527814050087-3793815479db",          # Wireless mouse
    "kabel": "photo-1612815154858-60aa4c59eaa6",          # USB-C data cable
    "sabun": "photo-1608248543803-ba4f8c70ae0b",          # Body wash / soap bottle
    "sunscreen": "photo-1556229010-6c3f2c9ca5f8",      # Sunscreen skincare tube
    "shampoo": "photo-1535585209827-a15fcdbc4c2d",        # Shampoo bottle
    "vitamin": "photo-1584308666744-24d5c474f2ae",        # Vitamin C tablets/capsules
}

# Tuple: (id, nama, kategori, harga, tag, detail_singkat)
PRODUCTS = [
    ("kopi-susu", "Kopi Susu Gula Aren", "Makanan & Minuman", 18000, "Favorit", "Espresso house blend + susu creamy & aren asli"),
    ("matcha", "Matcha Latte", "Makanan & Minuman", 22000, "Baru", "Uji matcha premium Jepang, lembut & wangi"),
    ("croissant", "Croissant Butter", "Makanan & Minuman", 16000, "Best seller", "Pastry renyah berlapis mentega Prancis"),
    ("roti-cokelat", "Roti Cokelat", "Makanan & Minuman", 12000, "", "Roti lembut isi dark chocolate lumer"),
    ("air-mineral", "Air Mineral 600 ml", "Makanan & Minuman", 5000, "", "Air pegunungan murni segar & higienis"),
    ("jus-jeruk", "Jus Jeruk Segar", "Makanan & Minuman", 15000, "Segar", "Perasan jeruk manis alami tanpa pengawet"),
    ("beras", "Beras Premium 5 kg", "Sembako", 76000, "Hemat", "Beras pulen putih bersih kualitas pilihan"),
    ("minyak", "Minyak Goreng 1 L", "Sembako", 18500, "", "Minyak sawit jernih 2x penyaringan"),
    ("gula", "Gula Pasir 1 kg", "Sembako", 17000, "", "Gula kristal putih murni kemasan rapi"),
    ("telur", "Telur Ayam 1 kg", "Sembako", 29500, "", "Telur ayam negeri segar pilihan harian"),
    ("mi-instan", "Mi Instan Goreng", "Sembako", 3500, "Favorit", "Mi kenyal dengan bumbu gurih khas"),
    ("susu", "Susu UHT 1 L", "Sembako", 21000, "", "Susu sapi full cream kaya kalsium"),
    ("kaos", "Kaos Basic Unisex", "Fashion", 89000, "Baru", "Cotton combed 24s adem & nyaman dipakai"),
    ("totebag", "Totebag Kanvas", "Fashion", 45000, "Favorit", "Kanvas tebal muat laptop & buku kuliah"),
    ("topi", "Topi Casual", "Fashion", 55000, "", "Model baseball cap minimalis unisex"),
    ("kaos-kaki", "Kaos Kaki 3 Pasang", "Fashion", 32000, "Hemat", "Bahan katun breathable anti gerah"),
    ("earbuds", "Earbuds Bluetooth", "Elektronik", 189000, "Populer", "Audio jernih TWS + charging case ringkas"),
    ("charger", "Charger USB-C 20W", "Elektronik", 125000, "", "Fast charging aman dengan proteksi suhu"),
    ("mouse", "Mouse Wireless", "Elektronik", 99000, "Baru", "Silent click 2.4GHz ergonomis & presisi"),
    ("kabel", "Kabel Data USB-C", "Elektronik", 39000, "", "Kabel braided kuat dukung transfer cepat"),
    ("sabun", "Sabun Mandi 450 ml", "Perawatan", 18000, "", "Busa lembut melembapkan kulit seharian"),
    ("sunscreen", "Sunscreen SPF 50", "Perawatan", 72000, "Favorit", "Proteksi UV ringan tanpa whitecast"),
    ("shampoo", "Shampoo Daily Care", "Perawatan", 32000, "", "Menutrisi akar rambut agar halus berkilau"),
    ("vitamin", "Vitamin C Tablet", "Perawatan", 28000, "", "Suplemen harian penjaga daya tahan tubuh"),
]

PRODUCT_BY_ID = {
    row[0]: {
        "id": row[0],
        "name": row[1],
        "category": row[2],
        "price": row[3],
        "tag": row[4],
        "desc": row[5],
    }
    for row in PRODUCTS
}
CATEGORIES = ["Semua produk"] + list(dict.fromkeys(row[2] for row in PRODUCTS))


def rupiah(value):
    return f"Rp {value:,.0f}".replace(",", ".")


def image_url(photo_id, width=900):
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w={width}&q=85"


# ---------------------------------------------------------
# CSS RED NOIR + ANIMASI GLOSSY HOVER & TERANG/GELAP
# ---------------------------------------------------------
def inject_menu_css():
    dark = st.session_state.get("dark_mode", True)
    if dark:
        palette = """
            --ink: #ffffff;
            --muted: #a1a1aa;
            --subtle: #d4d4d8;
            --surface: rgba(10, 10, 12, 0.78);
            --surface-card: linear-gradient(180deg, rgba(24, 24, 27, 0.55) 0%, #000000 100%);
            --surface2: rgba(24, 24, 27, 0.85);
            --line: rgba(255, 255, 255, 0.10);
            --card-shadow: 0 18px 45px rgba(0, 0, 0, 0.65);
            --accent: #ef233c;
            --stroke-color: rgba(255, 255, 255, 0.10);
        """
    else:
        palette = """
            --ink: #09090b;
            --muted: #52525b;
            --subtle: #3f3f46;
            --surface: rgba(255, 255, 255, 0.88);
            --surface-card: linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, #f8fafc 100%);
            --surface2: rgba(244, 244, 245, 0.95);
            --line: rgba(9, 9, 11, 0.10);
            --card-shadow: 0 12px 32px rgba(239, 35, 60, 0.08);
            --accent: #ef233c;
            --stroke-color: rgba(0, 0, 0, 0.10);
        """

    st.markdown(
        f"""
        <style>
        :root {{ {palette} }}

        .block-container {{
            max-width: 1480px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }}
        h1, h2, h3, h4 {{
            font-family: 'Manrope', sans-serif !important;
            color: var(--ink) !important;
            letter-spacing: -0.03em;
        }}
        p, label, [data-testid="stCaptionContainer"] {{
            color: var(--subtle) !important;
        }}

        /* Animasi Keyframes */
        @keyframes cinemaPan {{
            0% {{ transform: scale(1.03) translateX(-1%); }}
            100% {{ transform: scale(1.12) translateX(1.2%); }}
        }}
        @keyframes cardEntrance {{
            0% {{ opacity: 0; transform: translateY(16px) scale(0.98); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        @keyframes tagPulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.05); }}
        }}

        /* Brand Lockup Sidebar */
        .brand-lockup {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 6px 4px 16px;
        }}
        .brand-mark {{
            width: 38px;
            height: 38px;
            display: grid;
            place-items: center;
            border-radius: 10px;
            background: rgba(239, 35, 60, 0.14);
            border: 1px solid rgba(239, 35, 60, 0.45);
            box-shadow: 0 0 20px rgba(239, 35, 60, 0.25);
        }}
        .brand-diamond {{
            width: 15px;
            height: 15px;
            background: #ef233c;
            border-radius: 3px;
            transform: rotate(45deg);
            box-shadow: 0 0 12px rgba(239, 35, 60, 0.75);
        }}
        .brand-name {{
            font-family: 'Manrope', sans-serif;
            font-size: 19px;
            font-weight: 800;
            color: var(--ink);
            letter-spacing: -0.02em;
        }}
        .brand-caption {{ color: var(--muted); font-size: 12px; }}

        /* Sidebar Navigation Pill */
        [data-testid="stSidebar"] .stRadio > div {{ gap: 8px; }}
        [data-testid="stSidebar"] .stRadio label {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 9999px;
            padding: 10px 14px !important;
            margin: 0 !important;
            transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1) !important;
            width: 100%;
        }}
        [data-testid="stSidebar"] .stRadio label:hover {{
            border-color: #ef233c;
            transform: translateX(4px);
        }}

        /* Cinema Hero Banner (Red Noir) */
        .cinema {{
            height: 210px;
            position: relative;
            overflow: hidden;
            border-radius: 18px;
            margin: 4px 0 24px;
            border: 1px solid var(--line);
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
        }}
        .cinema img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            filter: brightness(0.32) contrast(1.1) saturate(0.75);
            animation: cinemaPan 16s ease-in-out infinite alternate;
        }}
        .cinema::after {{
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(105deg, rgba(0, 0, 0, 0.94) 0%, rgba(26, 5, 5, 0.80) 55%, rgba(239, 35, 60, 0.28) 100%);
            pointer-events: none;
        }}
        .cinema-copy {{
            position: absolute;
            z-index: 2;
            inset: 0;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 28px 36px;
            animation: cardEntrance 0.65s ease both;
        }}
        .kicker {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            width: fit-content;
            padding: 5px 14px;
            border-radius: 9999px;
            background: rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            color: #fecaca;
            font-family: 'Manrope', sans-serif;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.12em;
            margin-bottom: 12px;
        }}
        .kicker::before {{
            content: "";
            width: 7px;
            height: 7px;
            border-radius: 9999px;
            background: #ef233c;
            box-shadow: 0 0 10px #ef233c;
        }}
        .cinema-copy h1 {{
            color: #ffffff !important;
            font-size: 32px;
            font-weight: 700;
            margin: 0 0 6px;
            letter-spacing: -0.03em;
        }}
        .cinema-copy p {{
            color: #a1a1aa !important;
            margin: 0;
            max-width: 620px;
            font-size: 14px;
        }}

        /* Stat Cards (Red Noir Bento) */
        .stat-card {{
            position: relative;
            overflow: hidden;
            background: var(--surface-card);
            backdrop-filter: blur(18px);
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 20px 22px;
            box-shadow: var(--card-shadow);
            animation: cardEntrance 0.55s ease both;
            transition: all 0.32s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stat-card::after {{
            content: "";
            position: absolute;
            inset: 0;
            opacity: 0;
            pointer-events: none;
            background: radial-gradient(circle at top right, rgba(239, 35, 60, 0.14), transparent 70%);
            transition: opacity 0.32s ease;
        }}
        .stat-card:hover::after {{
            opacity: 1;
        }}
        .stat-card:hover {{
            transform: translateY(-4px);
            border-color: rgba(239, 35, 60, 0.5);
            box-shadow: 0 16px 38px rgba(239, 35, 60, 0.16);
        }}
        .stat-bar {{
            height: 3px;
            width: 44px;
            border-radius: 99px;
            margin-bottom: 12px;
        }}
        .stat-label {{
            color: var(--muted);
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
        }}
        .stat-value {{
            color: var(--ink);
            font-size: 26px;
            font-weight: 800;
            margin-top: 6px;
            font-family: 'Manrope', 'JetBrains Mono', monospace;
            letter-spacing: -0.02em;
        }}

        /* Crimson Highlight Banner (Red Noir Accent) */
        .noir-crimson-banner {{
            background: #ef233c;
            border-radius: 16px;
            padding: 22px 28px;
            margin: 18px 0;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
            flex-wrap: wrap;
            box-shadow: 0 18px 40px rgba(239, 35, 60, 0.25);
        }}
        .noir-crimson-title {{
            font-family: 'Manrope', sans-serif;
            font-size: 20px;
            font-weight: 800;
            color: #000000;
            letter-spacing: -0.02em;
            margin: 0 0 4px;
        }}
        .noir-crimson-sub {{
            font-size: 13px;
            font-weight: 600;
            color: rgba(0, 0, 0, 0.72);
            margin: 0;
        }}
        .noir-crimson-badge {{
            background: #000000;
            color: #ffffff;
            font-family: 'Manrope', sans-serif;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            padding: 8px 16px;
            border-radius: 9999px;
        }}

        /* =========================================================
           KARTU PRODUK RED NOIR + ANIMASI GLOSSY SHEEN ON HOVER
           ========================================================= */
        .product-card {{
            position: relative;
            overflow: hidden;
            background: var(--surface-card);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid var(--line);
            border-radius: 14px;
            margin-bottom: 10px;
            box-shadow: var(--card-shadow);
            animation: cardEntrance 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
            transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1),
                        box-shadow 0.35s ease,
                        border-color 0.35s ease;
        }}
        .product-card::after {{
            content: "";
            position: absolute;
            top: -40%;
            left: -130%;
            width: 75%;
            height: 190%;
            background: linear-gradient(
                115deg,
                transparent 15%,
                rgba(255, 255, 255, 0.26) 48%,
                rgba(239, 35, 60, 0.12) 55%,
                transparent 80%
            );
            transform: rotate(18deg);
            transition: left 0.72s cubic-bezier(0.22, 1, 0.36, 1);
            pointer-events: none;
            z-index: 4;
        }}
        .product-card:hover::after {{
            left: 145%;
        }}
        .product-card:hover {{
            transform: translateY(-6px) scale(1.015);
            border-color: var(--cat-color, #ef233c);
            box-shadow: 0 18px 40px var(--cat-glow, rgba(239, 35, 60, 0.28));
        }}

        .product-accent-top {{
            height: 3px;
            width: 100%;
            background: var(--cat-grad, linear-gradient(90deg, #ef233c, #b91c1c));
        }}
        .product-photo-wrap {{
            position: relative;
            height: 152px;
            width: 100%;
            overflow: hidden;
            background: var(--surface2);
        }}
        .product-photo {{
            height: 100%;
            width: 100%;
            object-fit: cover;
            display: block;
            transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .product-card:hover .product-photo {{
            transform: scale(1.08);
        }}
        .product-photo-wrap::after {{
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(to top, rgba(0, 0, 0, 0.72) 0%, transparent 55%);
            pointer-events: none;
        }}
        .product-tag-float {{
            position: absolute;
            top: 10px;
            right: 10px;
            z-index: 2;
            background: #ef233c;
            color: #ffffff;
            border-radius: 9999px;
            padding: 3px 10px;
            font-size: 10px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            box-shadow: 0 4px 14px rgba(239, 35, 60, 0.45);
            animation: tagPulse 2.6s ease-in-out infinite;
        }}
        .product-info {{
            padding: 13px 15px 15px;
        }}
        .product-cat-pill {{
            display: inline-block;
            font-size: 10.5px;
            font-weight: 700;
            padding: 3px 9px;
            border-radius: 9999px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            margin-bottom: 7px;
        }}
        .product-name {{
            font-family: 'Manrope', sans-serif;
            font-size: 15px;
            font-weight: 700;
            color: var(--ink);
            line-height: 1.3;
            margin-bottom: 4px;
        }}
        .product-desc {{
            font-size: 11.5px;
            color: var(--muted);
            line-height: 1.4;
            min-height: 32px;
            margin-bottom: 10px;
        }}
        .product-price-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-top: 1px solid var(--line);
            padding-top: 10px;
        }}
        .product-price {{
            font-family: 'Manrope', 'JetBrains Mono', monospace;
            font-size: 16px;
            font-weight: 800;
            color: #ef233c;
        }}

        /* Keranjang & Empty State */
        .cart-total {{
            border-top: 1px dashed var(--line);
            margin-top: 14px;
            padding-top: 14px;
            font-size: 18px;
            font-weight: 800;
            color: var(--ink);
            display: flex;
            justify-content: space-between;
        }}
        .cart-total-val {{
            font-family: 'Manrope', 'JetBrains Mono', monospace;
            color: #ef233c;
        }}
        .empty-state {{
            border: 1.5px dashed var(--line);
            border-radius: 14px;
            padding: 30px 18px;
            text-align: center;
            color: var(--muted);
        }}
        .section-eyebrow {{
            color: #ef233c;
            font-family: 'Manrope', sans-serif;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 10px;
        }}
        [data-testid="stDataFrame"] {{
            border: 1px solid var(--line);
            border-radius: 14px;
            overflow: hidden;
        }}

        /* Floating Pill Top Navigation Dock (Red Noir) */
        .nav-dock-wrap {{
            background: rgba(0, 0, 0, 0.65);
            backdrop-filter: blur(22px);
            -webkit-backdrop-filter: blur(22px);
            border: 1px solid var(--line);
            border-radius: 9999px;
            padding: 10px 22px;
            margin-bottom: 16px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            flex-wrap: wrap;
        }}
        .nav-dock-brand {{
            display: flex;
            align-items: center;
            gap: 10px;
            font-family: 'Manrope', sans-serif;
            font-weight: 700;
            font-size: 16px;
            color: #ffffff;
            letter-spacing: -0.02em;
        }}
        .nav-dock-dot {{
            width: 14px;
            height: 14px;
            border-radius: 3px;
            background: #ef233c;
            transform: rotate(45deg);
            box-shadow: 0 0 14px rgba(239, 35, 60, 0.75);
        }}
        .nav-status-chip {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-size: 11.5px;
            font-weight: 700;
            padding: 5px 14px;
            border-radius: 9999px;
            background: rgba(255, 255, 255, 0.05);
            color: #fecaca;
            border: 1px solid rgba(239, 35, 60, 0.35);
        }}

        /* Kartu Pesanan di Riwayat (Red Noir) */
        .history-order-card {{
            position: relative;
            overflow: hidden;
            background: var(--surface-card);
            backdrop-filter: blur(18px);
            border: 1px solid var(--line);
            border-radius: 14px;
            box-shadow: var(--card-shadow);
            margin-bottom: 10px;
            transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease;
        }}
        .history-order-card:hover {{
            transform: translateY(-4px);
            border-color: #ef233c;
        }}
        .history-card-top {{
            height: 4px;
            background: linear-gradient(90deg, #ef233c, #991b1b);
        }}
        .history-card-body {{
            padding: 15px 17px;
        }}
        .history-card-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
        }}
        .history-code {{
            font-family: 'JetBrains Mono', monospace;
            font-weight: 800;
            font-size: 12.5px;
            color: #ef233c;
        }}
        .history-badge {{
            font-size: 10px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            padding: 3px 10px;
            border-radius: 9999px;
            background: rgba(239, 35, 60, 0.14);
            color: #fca5a5;
            border: 1px solid rgba(239, 35, 60, 0.35);
        }}
        .history-customer {{
            font-family: 'Manrope', sans-serif;
            font-size: 15px;
            font-weight: 700;
            color: var(--ink);
            margin-bottom: 4px;
        }}
        .history-meta {{
            font-size: 12px;
            color: var(--muted);
            margin-bottom: 10px;
        }}
        .history-items {{
            font-size: 12px;
            color: var(--subtle);
            background: var(--surface2);
            border: 1px solid var(--line);
            border-radius: 10px;
            padding: 9px 11px;
            margin-bottom: 10px;
            line-height: 1.5;
        }}
        .history-total-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-top: 1px dashed var(--line);
            padding-top: 9px;
        }}
        .history-total-val {{
            font-family: 'Manrope', 'JetBrains Mono', monospace;
            font-size: 16px;
            font-weight: 800;
            color: var(--ink);
        }}

        /* Stroked Footer */
        .noir-footer-stroke {{
            text-align: center;
            padding: 34px 0 6px;
            opacity: 0.22;
            pointer-events: none;
            user-select: none;
        }}
        .noir-footer-stroke span {{
            font-family: 'Manrope', sans-serif;
            font-size: clamp(3.2rem, 10vw, 8.5rem);
            font-weight: 800;
            line-height: 1;
            letter-spacing: -0.05em;
            -webkit-text-stroke: 1px var(--stroke-color);
            color: transparent;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def photo_banner(photo_id, kicker, title, copy):
    st.markdown(
        f'<div class="cinema"><img src="{image_url(photo_id, 1400)}" alt="{html.escape(title)}">'
        f'<div class="cinema-copy"><div class="kicker">{html.escape(kicker)}</div>'
        f'<h1>{html.escape(title)}</h1><p>{html.escape(copy)}</p></div></div>',
        unsafe_allow_html=True,
    )


def product_card(product, show_tag=True):
    specific = PRODUCT_PHOTOS.get(product["id"])
    category_photo = CATEGORY_PHOTOS[product["category"]]
    photo = image_url(specific or category_photo, 900)
    fallback = image_url(category_photo, 900)
    theme = CATEGORY_THEME.get(
        product["category"],
        {"grad": "linear-gradient(135deg,#6366f1,#ec4899)", "glow": "rgba(99,102,241,0.35)", "badge_bg": "rgba(99,102,241,0.15)", "badge_tx": "#818cf8", "icon": "📦"},
    )
    tag = (
        f'<span class="product-tag-float">{html.escape(product["tag"])}</span>'
        if show_tag and product["tag"]
        else ""
    )
    return (
        f'<div class="product-card" style="--cat-grad:{theme["grad"]};--cat-glow:{theme["glow"]};--cat-color:{theme["badge_tx"]};">'
        f'<div class="product-accent-top"></div>'
        f'<div class="product-photo-wrap">'
        f'{tag}'
        f'<img class="product-photo" src="{photo}" onerror="this.onerror=null;this.src=\'{fallback}\'" alt="{html.escape(product["name"])}" loading="lazy">'
        f'</div>'
        f'<div class="product-info">'
        f'<span class="product-cat-pill" style="background:{theme["badge_bg"]};color:{theme["badge_tx"]};">{theme["icon"]} {html.escape(product["category"])}</span>'
        f'<div class="product-name">{html.escape(product["name"])}</div>'
        f'<div class="product-desc">{html.escape(product["desc"])}</div>'
        f'<div class="product-price-row">'
        f'<span class="product-price">{rupiah(product["price"])}</span>'
        f'<span style="font-size:11px;color:var(--muted);">Siap Jual</span>'
        f'</div></div></div>'
    )


def get_stats(get_db_connection, user_id):
    totals = (0, 0, 0)
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(id_transaksi), COALESCE(SUM(jumlah),0), COALESCE(SUM(total_harga),0) FROM transaksi_penjualan WHERE user_id=%s",
                    (user_id,),
                )
                totals = cur.fetchone() or totals
        except Exception as exc:
            st.error(f"Gagal memuat ringkasan: {exc}")
        finally:
            conn.close()
    return totals


def render_dashboard(get_db_connection, user_id, user_name):
    photo_banner(
        "photo-1556740738-b6a63e27c4df",
        "KASIRPRO • RINGKASAN TOKO",
        f"Halo, {user_name} 👋",
        "Semua performa penjualan, produk unggulan, dan transaksi harian tersaji rapi dalam satu layar.",
    )
    transaksi, barang, omzet = get_stats(get_db_connection, user_id)

    stat_items = [
        ("Total Transaksi", f"{transaksi:,}".replace(",", "."), "linear-gradient(90deg,#ef233c,#b91c1c)"),
        ("Produk Terjual", f"{barang:,} pcs".replace(",", "."), "linear-gradient(90deg,#60a5fa,#3b82f6)"),
        ("Total Pendapatan", rupiah(omzet), "linear-gradient(90deg,#facc15,#ef233c)"),
    ]
    for col, (label, value, grad) in zip(st.columns(3, gap="medium"), stat_items):
        with col:
            st.markdown(
                f'<div class="stat-card"><div class="stat-bar" style="background:{grad};"></div>'
                f'<div class="stat-label">{label}</div><div class="stat-value">{value}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="noir-crimson-banner">
            <div>
                <div class="noir-crimson-title">Siap Melayani Pelanggan Lebih Cepat</div>
                <div class="noir-crimson-sub">Pilih produk dari katalog Red Noir, proses keranjang, dan cetak kartu pesanan otomatis ke Epson L3210.</div>
            </div>
            <div class="noir-crimson-badge">◆ KasirPro 2.0</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        c1, c2 = st.columns([1.6, 1], vertical_alignment="center")
        with c1:
            st.markdown("### ✨ Mulai Berjualan")
            st.caption("Pilih produk dari katalog lengkap untuk membuat transaksi pelanggan dengan cepat.")
        with c2:
            if st.button("🛒 Buka Kasir & Pilih Produk →", type="primary", use_container_width=True):
                st.session_state["active_page"] = "Kasir / Produk"
                st.rerun()

    st.markdown("#### 🌟 Produk Pilihan Hari Ini")
    for col, row in zip(st.columns(4, gap="medium"), PRODUCTS[:4]):
        with col:
            st.markdown(product_card(PRODUCT_BY_ID[row[0]], True), unsafe_allow_html=True)


def render_catalog(get_db_connection, user_id):
    photo_banner(
        "photo-1542838132-92c53300491e",
        "KASIR • KATALOG PRODUK BERWARNA",
        "Pilih Produk & Layani Pelanggan",
        "Arahkan kursor ke kartu produk untuk melihat efek glossy, lalu konfirmasi pesanan untuk dicetak di Epson L3210.",
    )

    confirmed_order = st.session_state.get("last_confirmed_order")
    if confirmed_order:
        auto_print = bool(st.session_state.pop("auto_print_order", False))
        print_status = st.session_state.pop("print_status_msg", None)
        with st.container(border=True):
            h_left, h_right = st.columns([2, 1], vertical_alignment="center")
            with h_left:
                st.markdown(f"### ✅ Pesanan `{confirmed_order['order_code']}` Dikonfirmasi!")
                st.caption("Kartu pesanan otomatis diproses untuk cetak **Epson L3210**.")
            with h_right:
                if st.button("🆕 Pesanan Baru / Tutup Kartu", use_container_width=True, key="close_confirmed_card"):
                    st.session_state["last_confirmed_order"] = None
                    st.session_state["auto_print_order"] = False
                    st.rerun()
            if print_status:
                kind, msg = print_status
                if kind == "success":
                    st.success(f"🖨️ {msg}")
                else:
                    st.info(f"🖨️ {msg}")
            printer_l3210.render_printable_order_card(
                confirmed_order,
                key_prefix="confirmed_checkout",
                auto_print=auto_print,
            )
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    search_col, category_col = st.columns([1.5, 1], gap="medium")
    with search_col:
        search = st.text_input("Cari produk", placeholder="🔍 Cari nama produk atau deskripsi...", label_visibility="collapsed", key="product_search")
    with category_col:
        category = st.selectbox("Kategori", CATEGORIES, label_visibility="collapsed", key="product_category")

    filtered = [PRODUCT_BY_ID[row[0]] for row in PRODUCTS if category == "Semua produk" or row[2] == category]
    if search.strip():
        term = search.strip().lower()
        filtered = [
            p for p in filtered
            if term in p["name"].lower() or term in p["category"].lower() or term in p["desc"].lower()
        ]

    cart = st.session_state.setdefault("kasir_cart", {})
    product_col, cart_col = st.columns([1.85, 1], gap="large")

    with product_col:
        st.markdown(f'<div class="section-eyebrow">Menampilkan {len(filtered)} produk</div>', unsafe_allow_html=True)
        if not filtered:
            st.info("Produk tidak ditemukan. Coba kata kunci atau kategori lain.")
        for start in range(0, len(filtered), 3):
            for col, product in zip(st.columns(3, gap="medium"), filtered[start:start + 3]):
                with col:
                    st.markdown(product_card(product), unsafe_allow_html=True)
                    if st.button("＋ Tambah ke Keranjang", key=f"add_{product['id']}", use_container_width=True):
                        cart[product["id"]] = cart.get(product["id"], 0) + 1
                        st.rerun()
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    with cart_col:
        st.markdown('<div class="section-eyebrow">Pesanan saat ini</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("#### 🧺 Keranjang Belanja")
            if not cart:
                st.markdown(
                    '<div class="empty-state">Keranjang masih kosong.<br><small>Klik tombol Tambah pada produk di samping.</small></div>',
                    unsafe_allow_html=True,
                )
            else:
                total = 0
                for product_id in list(cart):
                    product = PRODUCT_BY_ID.get(product_id)
                    if not product or cart[product_id] <= 0:
                        cart.pop(product_id, None)
                        continue
                    qty = cart[product_id]
                    line_total = qty * product["price"]
                    total += line_total
                    st.markdown(f"**{product['name']}**  \n{rupiah(product['price'])} × {qty} = **{rupiah(line_total)}**")
                    a, b, c = st.columns([1, 1, 2])
                    with a:
                        if st.button("−", key=f"minus_{product_id}", use_container_width=True):
                            if qty <= 1:
                                cart.pop(product_id, None)
                            else:
                                cart[product_id] = qty - 1
                            st.rerun()
                    with b:
                        if st.button("＋", key=f"plus_{product_id}", use_container_width=True):
                            cart[product_id] = qty + 1
                            st.rerun()
                    with c:
                        if st.button("🗑️ Hapus", key=f"remove_{product_id}", use_container_width=True):
                            cart.pop(product_id, None)
                            st.rerun()
                    st.divider()

                st.markdown(
                    f'<div class="cart-total"><span>Total Bayar</span><span class="cart-total-val">{rupiah(total)}</span></div>',
                    unsafe_allow_html=True,
                )
                st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
                st.markdown("#### 💳 Detail Pembayaran")
                customer = st.text_input("Nama pelanggan", value="Pelanggan Umum", key="checkout_customer")
                payment = st.selectbox(
                    "Metode pembayaran",
                    ["Tunai / Cash", "QRIS", "Transfer Bank", "Kartu Debit / Kredit"],
                    key="checkout_payment",
                )
                if st.button("✅ Konfirmasi & Cetak Pesanan", type="primary", use_container_width=True, key="checkout_submit"):
                    if not customer.strip():
                        st.warning("Nama pelanggan perlu diisi.")
                    else:
                        conn = get_db_connection()
                        if conn:
                            try:
                                inserted_ids = []
                                order_items = []
                                with conn.cursor() as cur:
                                    for product_id, qty in cart.items():
                                        p = PRODUCT_BY_ID[product_id]
                                        subtotal = p["price"] * qty
                                        cur.execute(
                                            "INSERT INTO transaksi_penjualan (user_id,tanggal,nama_pelanggan,nama_barang,kategori,harga_satuan,jumlah,total_harga,metode_pembayaran) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id_transaksi",
                                            (user_id, date.today(), customer.strip(), p["name"], p["category"], p["price"], qty, subtotal, payment),
                                        )
                                        row_id = cur.fetchone()
                                        if row_id:
                                            inserted_ids.append(row_id[0])
                                        order_items.append({
                                            "name": p["name"],
                                            "category": p["category"],
                                            "price": p["price"],
                                            "qty": qty,
                                            "subtotal": subtotal,
                                        })
                                conn.commit()
                                first_id = inserted_ids[0] if inserted_ids else 1
                                confirmed_order = {
                                    "order_code": f"KP-{date.today():%Y%m%d}-{first_id:04d}",
                                    "tanggal": date.today().strftime("%d %b %Y"),
                                    "waktu": datetime.now().strftime("%H:%M"),
                                    "pelanggan": customer.strip(),
                                    "kasir": st.session_state.get("nama") or "Kasir",
                                    "metode_pembayaran": payment,
                                    "status": "PESANAN DIKONFIRMASI",
                                    "items": order_items,
                                }
                                st.session_state["last_confirmed_order"] = confirmed_order
                                printed_ok, print_msg = printer_l3210.auto_print_to_l3210(confirmed_order)
                                if printed_ok:
                                    st.session_state["print_status_msg"] = ("success", print_msg)
                                    st.session_state["auto_print_order"] = False
                                else:
                                    st.session_state["print_status_msg"] = ("info", print_msg)
                                    st.session_state["auto_print_order"] = True
                                st.session_state["kasir_cart"] = {}
                                st.success("Pesanan dikonfirmasi & disimpan! Kartu pesanan siap dicetak di Epson L3210.")
                                st.balloons()
                                st.rerun()
                            except Exception as exc:
                                conn.rollback()
                                st.error(f"Transaksi gagal disimpan: {exc}")
                            finally:
                                conn.close()


def _group_orders_from_rows(rows, user_name):
    """Kelompokkan baris transaksi menjadi Kartu Pesanan yang rapi."""
    grouped = {}
    for row in rows:
        id_tx, tgl, pelanggan, barang, kategori, harga, qty, total, metode = row
        group_key = (str(tgl), str(pelanggan), str(metode))
        if group_key not in grouped:
            tgl_compact = str(tgl).replace("-", "")
            grouped[group_key] = {
                "order_code": f"KP-{tgl_compact}-{int(id_tx):04d}",
                "tanggal": tgl.strftime("%d %b %Y") if hasattr(tgl, "strftime") else str(tgl),
                "waktu": "Tercatat",
                "pelanggan": pelanggan,
                "kasir": user_name,
                "metode_pembayaran": metode,
                "status": "PESANAN DIKONFIRMASI",
                "items": [],
                "total_harga": 0,
                "total_qty": 0,
            }
        grouped[group_key]["items"].append({
            "name": barang,
            "category": kategori,
            "price": int(harga),
            "qty": int(qty),
            "subtotal": int(total),
        })
        grouped[group_key]["total_harga"] += int(total)
        grouped[group_key]["total_qty"] += int(qty)
    return list(grouped.values())


def render_sales(get_db_connection, user_id, username):
    photo_banner(
        "photo-1551836022-d5d88e9218df",
        "LAPORAN & KARTU PESANAN",
        "Riwayat Transaksi & Cetak Ulang",
        "Lihat pesanan dalam bentuk kartu modern, cetak ulang ke Epson L3210, atau unduh laporan CSV.",
    )
    conn = get_db_connection()
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id_transaksi,tanggal,nama_pelanggan,nama_barang,kategori,harga_satuan,jumlah,total_harga,metode_pembayaran FROM transaksi_penjualan WHERE user_id=%s ORDER BY id_transaksi DESC",
                (user_id,),
            )
            rows = cur.fetchall()
    except Exception as exc:
        st.error(f"Gagal mengambil riwayat transaksi: {exc}")
        return
    finally:
        conn.close()

    if not rows:
        st.markdown('<div class="empty-state">Belum ada transaksi. Buka menu <b>Kasir / Produk</b> untuk mulai berjualan.</div>', unsafe_allow_html=True)
        return

    df = pd.DataFrame(
        rows,
        columns=["ID Transaksi", "Tanggal", "Nama Pelanggan", "Nama Barang", "Kategori", "Harga Satuan (Rp)", "Jumlah (Qty)", "Total Harga (Rp)", "Metode Pembayaran"],
    )
    user_name = st.session_state.get("nama") or username
    orders = _group_orders_from_rows(rows, user_name)

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        st.markdown(
            f'<div class="stat-card"><div class="stat-bar" style="background:linear-gradient(90deg,#ef233c,#b91c1c);"></div>'
            f'<div class="stat-label">Kartu Pesanan</div><div class="stat-value">{len(orders):,}</div></div>'.replace(",", "."),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="stat-card"><div class="stat-bar" style="background:linear-gradient(90deg,#60a5fa,#3b82f6);"></div>'
            f'<div class="stat-label">Item Terjual</div><div class="stat-value">{int(df["Jumlah (Qty)"].sum()):,} pcs</div></div>'.replace(",", "."),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="stat-card"><div class="stat-bar" style="background:linear-gradient(90deg,#facc15,#ef233c);"></div>'
            f'<div class="stat-label">Total Penjualan</div><div class="stat-value">{rupiah(df["Total Harga (Rp)"].sum())}</div></div>',
            unsafe_allow_html=True,
        )

    selected_print = st.session_state.get("history_print_order")
    if selected_print:
        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            p_left, p_right = st.columns([2, 1], vertical_alignment="center")
            with p_left:
                st.markdown(f"### 🖨️ Preview Cetak Kartu `{selected_print['order_code']}`")
                st.caption("Kartu pesanan berwarna siap dicetak ke **Epson L3210**.")
            with p_right:
                if st.button("✖️ Tutup Preview", use_container_width=True, key="close_history_print"):
                    st.session_state["history_print_order"] = None
                    st.rerun()
            printer_l3210.render_printable_order_card(selected_print, key_prefix=f"hist_{selected_print['order_code']}")

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    view_col, dl_col = st.columns([2, 1], vertical_alignment="center")
    with view_col:
        view_mode = st.radio(
            "Mode Tampilan",
            ["🃏 Kartu Pesanan", "📊 Tabel Lengkap"],
            horizontal=True,
            label_visibility="collapsed",
            key="sales_view_mode",
        )
    with dl_col:
        st.download_button(
            "⬇️ Unduh Laporan CSV",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"Laporan_Penjualan_{username}_{date.today():%Y%m%d}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    if view_mode == "🃏 Kartu Pesanan":
        for start in range(0, len(orders), 3):
            for col, order in zip(st.columns(3, gap="medium"), orders[start:start + 3]):
                with col:
                    items_preview = "<br>".join(
                        f"• <b>{html.escape(it['name'])}</b> × {it['qty']} ({rupiah(it['subtotal'])})"
                        for it in order["items"][:4]
                    )
                    if len(order["items"]) > 4:
                        items_preview += f"<br><i>+{len(order['items']) - 4} item lainnya...</i>"

                    st.markdown(
                        f'<div class="history-order-card">'
                        f'<div class="history-card-top"></div>'
                        f'<div class="history-card-body">'
                        f'<div class="history-card-head">'
                        f'<span class="history-code">{html.escape(order["order_code"])}</span>'
                        f'<span class="history-badge">✓ Dikonfirmasi</span>'
                        f'</div>'
                        f'<div class="history-customer">👤 {html.escape(order["pelanggan"])}</div>'
                        f'<div class="history-meta">📅 {html.escape(order["tanggal"])} • 💳 {html.escape(order["metode_pembayaran"])}</div>'
                        f'<div class="history-items">{items_preview}</div>'
                        f'<div class="history-total-row">'
                        f'<span style="font-size:12px;color:var(--muted);">{order["total_qty"]} pcs</span>'
                        f'<span class="history-total-val">{rupiah(order["total_harga"])}</span>'
                        f'</div></div></div>',
                        unsafe_allow_html=True,
                    )
                    if st.button("🖨️ Cetak Kartu (L3210)", key=f"print_hist_{order['order_code']}", use_container_width=True):
                        st.session_state["history_print_order"] = order
                        st.rerun()
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    else:
        with st.container(border=True):
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "ID Transaksi": st.column_config.NumberColumn(format="#%d"),
                    "Harga Satuan (Rp)": st.column_config.NumberColumn(format="Rp %d"),
                    "Total Harga (Rp)": st.column_config.NumberColumn(format="Rp %d"),
                    "Jumlah (Qty)": st.column_config.NumberColumn(format="%d pcs"),
                },
            )


def render_app(get_db_connection):
    inject_menu_css()
    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("nama") or "Kasir"
    username = st.session_state.get("username") or "user"

    if "active_page" not in st.session_state or st.session_state["active_page"] not in (
        "Dashboard",
        "Kasir / Produk",
        "Riwayat & Kartu",
        "Printer L3210",
    ):
        st.session_state["active_page"] = "Dashboard"

    cart = st.session_state.get("kasir_cart") or {}
    cart_count = sum(int(q) for q in cart.values() if q > 0)
    printer_info = printer_l3210.detect_epson_l3210()

    nav_items = [
        ("Dashboard", "🏠 Dashboard"),
        ("Kasir / Produk", f"🛒 Kasir ({cart_count})" if cart_count else "🛒 Kasir & Produk"),
        ("Riwayat & Kartu", "🧾 Riwayat & Kartu"),
        ("Printer L3210", "🖨️ Printer L3210"),
    ]

    with st.sidebar:
        st.markdown(
            '<div class="brand-lockup"><div class="brand-mark"><div class="brand-diamond"></div></div>'
            '<div><div class="brand-name">KasirPro</div><div class="brand-caption">Red Noir POS Cloud</div></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div style="background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:10px 14px;margin-bottom:12px;">'
            f'<div style="font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:0.06em;">Kasir Aktif</div>'
            f'<div style="font-weight:700;color:var(--ink);">👤 {html.escape(user_name)}</div>'
            f'<div style="font-size:12px;color:var(--accent);">@{html.escape(username)}</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="section-eyebrow">Navigasi Utama</div>', unsafe_allow_html=True)
        for page_id, label in nav_items:
            is_active = st.session_state["active_page"] == page_id
            if st.button(
                label,
                key=f"side_nav_{page_id}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["active_page"] = page_id
                st.rerun()

        st.divider()
        st.caption(f"🖨️ {printer_info['name']} • {printer_info['status']}")
        st.caption(f"✨ Katalog aktif • {len(PRODUCTS)} produk berwarna")
        if st.button("🚪 Keluar", use_container_width=True, key="sidebar_logout_btn"):
            for key in ("logged_in", "user_id", "nama", "username", "kasir_cart", "last_confirmed_order", "history_print_order", "active_page"):
                st.session_state[key] = False if key == "logged_in" else None
            st.rerun()

    # Top Glassmorphic Navigation Bar (Stabil & Modern)
    st.markdown(
        f'<div class="nav-dock-wrap">'
        f'<div class="nav-dock-brand"><span class="nav-dock-dot"></span><span>KasirPro Workspace</span></div>'
        f'<div class="nav-status-chip">🖨️ {html.escape(printer_info["name"])}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    top_cols = st.columns(len(nav_items), gap="small")
    for col, (page_id, label) in zip(top_cols, nav_items):
        with col:
            is_active = st.session_state["active_page"] == page_id
            if st.button(
                label,
                key=f"top_nav_{page_id}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["active_page"] = page_id
                st.rerun()

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    active = st.session_state["active_page"]
    if active == "Dashboard":
        render_dashboard(get_db_connection, user_id, user_name)
    elif active == "Kasir / Produk":
        render_catalog(get_db_connection, user_id)
    elif active == "Riwayat & Kartu":
        render_sales(get_db_connection, user_id, username)
    else:
        photo_banner(
            "photo-1612815154858-60aa4c59eaa6",
            "EPSON L3210 • PUSAT CETAK WARNA",
            "Printer Epson L3210 & Desain Kartu",
            "Uji cetak kartu pesanan berwarna dan pastikan tampilan cetak rapi sebelum melayani pelanggan.",
        )
        printer_l3210.render_printer_hub(user_name)

    st.markdown(
        '<div class="noir-footer-stroke"><span>KASIRPRO</span></div>',
        unsafe_allow_html=True,
    )
