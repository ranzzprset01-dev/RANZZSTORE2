import hashlib

import psycopg2
import streamlit as st

import menu

# ---------------------------------------------------------
# KONFIGURASI HALAMAN
# ---------------------------------------------------------
st.set_page_config(
    page_title="KasirPro — Red Noir POS",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------
# FUNGSI KONEKSI SUPABASE POSTGRESQL
# ---------------------------------------------------------
def get_db_connection():
    try:
        if "DATABASE_URL" in st.secrets:
            return psycopg2.connect(st.secrets["DATABASE_URL"])
        return psycopg2.connect(
            host=st.secrets.get("DB_HOST"),
            dbname=st.secrets.get("DB_NAME", "postgres"),
            user=st.secrets.get("DB_USER", "postgres"),
            password=st.secrets.get("DB_PASSWORD"),
            port=st.secrets.get("DB_PORT", 5432),
            sslmode="require",
        )
    except Exception as exc:
        st.error(f"Gagal terhubung ke database Supabase: {exc}")
        st.info("Pastikan DATABASE_URL atau konfigurasi DB_* tersedia di Streamlit Secrets.")
        return None


# ---------------------------------------------------------
# FUNGSI KEAMANAN (HASH PASSWORD)
# ---------------------------------------------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# ---------------------------------------------------------
# TEMA RED NOIR (BLACK + #EF233C CRIMSON + ANIMASI)
# ---------------------------------------------------------
def inject_custom_css():
    dark_mode = st.session_state.get("dark_mode", True)
    if dark_mode:
        palette = """
            --accent-red: #ef233c;
            --accent-red-dark: #b91c1c;
            --accent-red-glow: rgba(239, 35, 60, 0.45);
            --bg-main: #000000;
            --bg-grad: linear-gradient(180deg, #1a0505 0%, #050202 38%, #000000 100%);
            --surface: rgba(12, 12, 14, 0.78);
            --surface-card: linear-gradient(180deg, rgba(24, 24, 27, 0.55) 0%, #000000 100%);
            --surface-strong: rgba(24, 24, 27, 0.92);
            --sidebar-bg: linear-gradient(180deg, rgba(12, 4, 5, 0.98) 0%, rgba(0, 0, 0, 0.98) 100%);
            --ink: #ffffff;
            --muted: #a1a1aa;
            --subtle: #d4d4d8;
            --line: rgba(255, 255, 255, 0.10);
            --line-hover: rgba(255, 255, 255, 0.22);
            --input-bg: rgba(255, 255, 255, 0.04);
            --shadow: 0 24px 60px rgba(0, 0, 0, 0.75);
            --tab-bg: rgba(255, 255, 255, 0.04);
            --grid-line: rgba(255, 255, 255, 0.03);
            --stroke-color: rgba(255, 255, 255, 0.10);
        """
    else:
        palette = """
            --accent-red: #ef233c;
            --accent-red-dark: #b91c1c;
            --accent-red-glow: rgba(239, 35, 60, 0.25);
            --bg-main: #fafafa;
            --bg-grad: linear-gradient(180deg, #fff1f2 0%, #fafafa 45%, #ffffff 100%);
            --surface: rgba(255, 255, 255, 0.88);
            --surface-card: linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, #f8fafc 100%);
            --surface-strong: rgba(255, 255, 255, 0.96);
            --sidebar-bg: linear-gradient(180deg, #ffffff 0%, #fff1f2 100%);
            --ink: #09090b;
            --muted: #52525b;
            --subtle: #3f3f46;
            --line: rgba(9, 9, 11, 0.10);
            --line-hover: rgba(239, 35, 60, 0.35);
            --input-bg: rgba(255, 255, 255, 0.95);
            --shadow: 0 18px 45px rgba(239, 35, 60, 0.08);
            --tab-bg: rgba(244, 244, 245, 0.9);
            --grid-line: rgba(0, 0, 0, 0.035);
            --stroke-color: rgba(0, 0, 0, 0.10);
        """

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Manrope:wght@200;400;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

        :root {{ {palette} }}

        @property --gradient-angle {{
            syntax: "<angle>";
            initial-value: 0deg;
            inherits: false;
        }}

        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes borderSpin {{
            from {{ --gradient-angle: 0deg; }}
            to {{ --gradient-angle: 360deg; }}
        }}
        @keyframes animStar {{
            from {{ transform: translateY(0px); }}
            to {{ transform: translateY(-2000px); }}
        }}
        @keyframes pingDot {{
            75%, 100% {{ transform: scale(2.1); opacity: 0; }}
        }}
        @keyframes themeMorph {{
            0% {{ transform: scale(0.85) rotate(-18deg); opacity: 0.4; }}
            60% {{ transform: scale(1.15) rotate(8deg); opacity: 1; }}
            100% {{ transform: scale(1) rotate(0deg); opacity: 1; }}
        }}

        ::selection {{
            background: #ef233c;
            color: #ffffff;
        }}

        .stApp {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
            background: var(--bg-grad) !important;
            background-attachment: fixed !important;
            color: var(--ink) !important;
        }}

        /* Subtle 40px Grid + Red Ambient Glow */
        .stApp::before {{
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            background-image:
                radial-gradient(circle at 50% 42%, rgba(239, 35, 60, 0.08) 0%, transparent 55%),
                linear-gradient(var(--grid-line) 1px, transparent 1px),
                linear-gradient(90deg, var(--grid-line) 1px, transparent 1px);
            background-size: 100% 100%, 40px 40px, 40px 40px;
            -webkit-mask-image: radial-gradient(circle at center, black 45%, transparent 90%);
            mask-image: radial-gradient(circle at center, black 45%, transparent 90%);
        }}

        /* Parallax Stars Layer */
        .noir-stars-wrap {{
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            overflow: hidden;
        }}
        .noir-stars-1 {{
            position: absolute;
            top: 0; left: 0;
            width: 1px; height: 1px;
            background: transparent;
            box-shadow: 234px 124px rgba(255,255,255,0.65), 654px 345px rgba(255,255,255,0.5), 876px 12px rgba(255,255,255,0.7), 1200px 800px rgba(255,255,255,0.55), 400px 1500px rgba(255,255,255,0.5), 1800px 200px rgba(255,255,255,0.6), 100px 1000px rgba(255,255,255,0.45), 900px 1900px rgba(255,255,255,0.55), 500px 600px rgba(255,255,255,0.6), 1400px 100px rgba(255,255,255,0.5), 300px 400px rgba(255,255,255,0.65), 1600px 1200px rgba(255,255,255,0.5);
            animation: animStar 50s linear infinite;
        }}
        .noir-stars-2 {{
            position: absolute;
            top: 0; left: 0;
            width: 2px; height: 2px;
            background: transparent;
            box-shadow: 123px 456px rgba(255,255,255,0.45), 789px 234px rgba(239,35,60,0.45), 456px 890px rgba(255,255,255,0.4), 1100px 300px rgba(255,255,255,0.5), 200px 1200px rgba(239,35,60,0.4), 1500px 500px rgba(255,255,255,0.45), 600px 1700px rgba(255,255,255,0.4), 1300px 900px rgba(255,255,255,0.5);
            animation: animStar 80s linear infinite;
        }}

        #MainMenu {{ visibility: hidden; }}
        footer {{ visibility: hidden; }}
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}
        [data-testid="stAppViewContainer"] > .main {{
            position: relative;
            z-index: 1;
        }}
        [data-testid="stSidebar"] {{
            background: var(--sidebar-bg) !important;
            border-right: 1px solid var(--line) !important;
            backdrop-filter: blur(20px) !important;
        }}

        h1, h2, h3, h4 {{
            font-family: 'Manrope', sans-serif !important;
            color: var(--ink) !important;
            letter-spacing: -0.03em;
        }}
        label, p, [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"] {{
            color: var(--subtle);
        }}

        /* Floating Pill Navbar (Login Page) */
        .noir-navbar {{
            max-width: 960px;
            margin: 0 auto 28px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: rgba(0, 0, 0, 0.65);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid var(--line);
            border-radius: 9999px;
            padding: 12px 24px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.65);
            animation: fadeInUp 0.6s ease-out both;
        }}
        .noir-brand {{
            display: flex;
            align-items: center;
            gap: 10px;
            font-family: 'Manrope', sans-serif;
            font-weight: 700;
            font-size: 18px;
            letter-spacing: -0.02em;
            color: #ffffff;
        }}
        .noir-diamond {{
            width: 16px;
            height: 16px;
            background: #ef233c;
            border-radius: 3px;
            transform: rotate(45deg);
            box-shadow: 0 0 14px rgba(239, 35, 60, 0.65);
        }}
        .noir-nav-links {{
            display: flex;
            align-items: center;
            gap: 24px;
            font-size: 13px;
            font-weight: 500;
            color: #a1a1aa;
        }}
        .noir-nav-cta {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 7px 16px;
            border-radius: 9999px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.14);
            color: #ffffff;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }}

        /* Hero Section */
        .noir-hero {{
            text-align: center;
            padding: 12px 10px 26px;
            animation: fadeInUp 0.75s ease-out both;
        }}
        .noir-live-pill {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 6px 16px;
            border-radius: 9999px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--line);
            backdrop-filter: blur(12px);
            margin-bottom: 22px;
        }}
        .noir-ping-wrap {{
            position: relative;
            display: inline-flex;
            width: 8px;
            height: 8px;
        }}
        .noir-ping-ring {{
            position: absolute;
            inset: 0;
            border-radius: 9999px;
            background: #f87171;
            opacity: 0.75;
            animation: pingDot 1.5s cubic-bezier(0, 0, 0.2, 1) infinite;
        }}
        .noir-ping-dot {{
            position: relative;
            width: 8px;
            height: 8px;
            border-radius: 9999px;
            background: #ef233c;
        }}
        .noir-pill-text {{
            font-family: 'Manrope', sans-serif;
            font-size: 12px;
            font-weight: 600;
            color: rgba(254, 226, 226, 0.9);
            letter-spacing: 0.03em;
        }}
        .noir-hero-title {{
            font-family: 'Manrope', sans-serif;
            font-size: clamp(2.4rem, 5vw, 4.1rem);
            font-weight: 700;
            line-height: 1.08;
            letter-spacing: -0.04em;
            margin: 0 0 18px;
        }}
        .noir-grad-text {{
            background: linear-gradient(180deg, #ffffff 0%, #ffffff 45%, rgba(255, 255, 255, 0.42) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .noir-red-word {{
            color: #ef233c;
            -webkit-text-fill-color: #ef233c;
            position: relative;
            display: inline-block;
        }}
        .noir-red-underline {{
            position: absolute;
            left: 0;
            bottom: -6px;
            width: 100%;
            height: 10px;
            color: #ef233c;
            opacity: 0.75;
        }}
        .noir-hero-sub {{
            font-size: 16px;
            color: var(--muted);
            max-width: 560px;
            margin: 0 auto;
            line-height: 1.65;
        }}

        /* Glass / Noir Card Container */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--surface-card) !important;
            backdrop-filter: blur(20px) !important;
            -webkit-backdrop-filter: blur(20px) !important;
            border: 1px solid var(--line) !important;
            border-radius: 16px !important;
            box-shadow: var(--shadow) !important;
            padding: 20px 22px !important;
            animation: fadeInUp 0.6s ease-out both;
            transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: var(--line-hover) !important;
        }}

        /* Input & Tabs */
        .stTextInput input, .stNumberInput input, [data-baseweb="select"] > div {{
            border-radius: 12px !important;
            background: var(--input-bg) !important;
            color: var(--ink) !important;
            border: 1px solid var(--line) !important;
            transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
        }}
        .stTextInput input:focus, .stNumberInput input:focus {{
            border-color: #ef233c !important;
            box-shadow: 0 0 0 3px rgba(239, 35, 60, 0.22) !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background: var(--tab-bg) !important;
            padding: 6px;
            border-radius: 9999px;
            border: 1px solid var(--line);
            backdrop-filter: blur(12px);
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 9999px;
            color: var(--muted) !important;
            font-weight: 600;
            font-size: 13px;
            flex: 1;
            justify-content: center;
            transition: all 0.25s ease !important;
        }}
        .stTabs [aria-selected="true"] {{
            background: #ef233c !important;
            color: #ffffff !important;
            box-shadow: 0 0 24px rgba(239, 35, 60, 0.42);
        }}
        .stTabs [data-baseweb="tab-highlight"] {{
            display: none !important;
        }}

        /* Buttons + Shiny CTA Primary */
        .stButton > button {{
            border-radius: 9999px !important;
            min-height: 46px;
            font-family: 'Manrope', sans-serif !important;
            font-weight: 700 !important;
            letter-spacing: 0.02em;
            border: 1px solid var(--line) !important;
            background: var(--surface-strong) !important;
            color: var(--ink) !important;
            transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1) !important;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            border-color: rgba(255, 255, 255, 0.28) !important;
            background: rgba(39, 39, 42, 0.95) !important;
        }}
        .stButton > button[kind="primary"] {{
            --gradient-angle: 0deg;
            background: linear-gradient(#000000, #000000) padding-box,
                conic-gradient(from var(--gradient-angle), transparent 0%, #ef233c 10%, #ef233c 25%, transparent 45%, transparent 100%) border-box !important;
            border: 2px solid transparent !important;
            color: #ffffff !important;
            box-shadow: 0 0 28px rgba(239, 35, 60, 0.25) !important;
            animation: borderSpin 2.5s linear infinite !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            background: linear-gradient(#120406, #000000) padding-box,
                conic-gradient(from var(--gradient-angle), transparent 0%, #ef233c 15%, #ff4d63 35%, transparent 55%, transparent 100%) border-box !important;
            box-shadow: 0 0 36px rgba(239, 35, 60, 0.48) !important;
            transform: translateY(-2px) scale(1.01);
        }}

        /* Bento Feature Strip */
        .noir-bento-grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
            margin-top: 26px;
        }}
        @media (max-width: 768px) {{
            .noir-bento-grid {{ grid-template-columns: 1fr; }}
            .noir-nav-links {{ display: none; }}
        }}
        .noir-bento-card {{
            position: relative;
            overflow: hidden;
            padding: 18px;
            border-radius: 14px;
            border: 1px solid var(--line);
            background: var(--surface-card);
            transition: border-color 0.3s ease, transform 0.3s ease;
        }}
        .noir-bento-card:hover {{
            border-color: rgba(239, 35, 60, 0.45);
            transform: translateY(-3px);
        }}
        .noir-bento-icon {{
            display: inline-flex;
            padding: 8px 10px;
            border-radius: 8px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--line);
            color: #ef233c;
            font-size: 16px;
            margin-bottom: 10px;
        }}
        .noir-bento-title {{
            font-family: 'Manrope', sans-serif;
            font-size: 14px;
            font-weight: 700;
            color: var(--ink);
            margin-bottom: 4px;
        }}
        .noir-bento-desc {{
            font-size: 12px;
            color: var(--muted);
            line-height: 1.5;
        }}

        /* Huge Stroked Footer */
        .noir-footer-stroke {{
            text-align: center;
            padding: 26px 0 8px;
            opacity: 0.28;
            pointer-events: none;
            user-select: none;
        }}
        .noir-footer-stroke span {{
            font-family: 'Manrope', sans-serif;
            font-size: clamp(3rem, 9vw, 7.5rem);
            font-weight: 800;
            line-height: 1;
            letter-spacing: -0.05em;
            -webkit-text-stroke: 1px var(--stroke-color);
            color: transparent;
        }}

        /* Theme Badge */
        .theme-pill {{
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px 12px;
            border-radius: 9999px;
            background: var(--surface);
            border: 1px solid var(--line);
            font-size: 12px;
            font-weight: 600;
            color: var(--muted);
            margin-bottom: 8px;
        }}
        .theme-icon-anim {{
            display: inline-block;
            font-size: 15px;
            animation: themeMorph 0.55s cubic-bezier(0.22, 1, 0.36, 1);
        }}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{ animation-duration: .01ms !important; transition-duration: .01ms !important; }}
        }}
        </style>
        <div class="noir-stars-wrap">
            <div class="noir-stars-1"></div>
            <div class="noir-stars-2"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# INISIALISASI SESSION STATE
# ---------------------------------------------------------
for key, default in (
    ("logged_in", False),
    ("user_id", None),
    ("nama", None),
    ("username", None),
    ("dark_mode", True),
    ("active_page", "Dashboard"),
    ("last_confirmed_order", None),
    ("history_print_order", None),
    ("auto_print_order", False),
):
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    dark_mode = st.session_state["dark_mode"]
    mode_icon = "◆" if dark_mode else "☀️"
    mode_label = "Red Noir Aktif" if dark_mode else "Pearl Noir Aktif"
    st.markdown(
        f'<div class="theme-pill"><span class="theme-icon-anim">{mode_icon}</span><span>{mode_label}</span></div>',
        unsafe_allow_html=True,
    )
    toggle_text = "☀️ Ganti ke Pearl Light" if dark_mode else "◆ Kembali ke Red Noir"
    if st.button(toggle_text, key="theme_toggle", use_container_width=True):
        st.session_state["dark_mode"] = not dark_mode
        st.rerun()

inject_custom_css()

# ---------------------------------------------------------
# ALUR NAVIGASI UTAMA
# ---------------------------------------------------------
if st.session_state["logged_in"]:
    menu.render_app(get_db_connection)
else:
    st.markdown(
        """
        <div class="noir-navbar">
            <div class="noir-brand">
                <div class="noir-diamond"></div>
                <span>KasirPro</span>
            </div>
            <div class="noir-nav-links">
                <span>POS Engine</span>
                <span>Katalog</span>
                <span>Epson L3210</span>
                <span>Cloud Sync</span>
            </div>
            <div class="noir-nav-cta">
                <span>Portal Kasir</span>
                <span>→</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center, _ = st.columns([0.85, 1.3, 0.85])
    with center:
        st.markdown(
            """
            <div class="noir-hero">
                <div class="noir-live-pill">
                    <span class="noir-ping-wrap">
                        <span class="noir-ping-ring"></span>
                        <span class="noir-ping-dot"></span>
                    </span>
                    <span class="noir-pill-text">KasirPro POS 2.0 • Cloud Ready</span>
                    <span style="color:#ef233c;font-size:12px;">→</span>
                </div>
                <h1 class="noir-hero-title">
                    <span class="noir-grad-text">Point of Sale</span><br/>
                    <span class="noir-grad-text">for the </span>
                    <span class="noir-red-word">
                        Future
                        <svg class="noir-red-underline" viewBox="0 0 100 10" preserveAspectRatio="none">
                            <path d="M0 5 Q 50 10 100 5" stroke="currentColor" stroke-width="2.5" fill="none" />
                        </svg>
                    </span>
                </h1>
                <p class="noir-hero-sub">
                    Sistem kasir modern dengan antarmuka Red Noir, sinkronisasi Supabase real-time, dan cetak kartu otomatis Epson L3210.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_login, tab_register = st.tabs(["🔐 Masuk Akun", "✨ Buat Akun Baru"])

        with tab_login:
            with st.container(border=True):
                st.markdown("### Selamat datang kembali")
                st.caption("Masuk untuk mengakses dashboard kasir dan katalog produk.")
                login_username = st.text_input("Username", key="login_username_input", placeholder="Username Anda")
                login_password = st.text_input("Password", type="password", key="login_pass_input", placeholder="Password Anda")
                if st.button("Start Selling — Masuk ke KasirPro →", key="btn_login_submit", type="primary", use_container_width=True):
                    if not login_username or not login_password:
                        st.warning("Mohon isi username dan password.")
                    else:
                        conn = get_db_connection()
                        if conn:
                            try:
                                with conn.cursor() as cursor:
                                    cursor.execute(
                                        "SELECT id, nama, username FROM users WHERE username = %s AND password = %s",
                                        (login_username.strip(), hash_password(login_password)),
                                    )
                                    user_data = cursor.fetchone()
                                if user_data:
                                    st.session_state.update({
                                        "logged_in": True,
                                        "user_id": user_data[0],
                                        "nama": user_data[1],
                                        "username": user_data[2],
                                    })
                                    st.rerun()
                                else:
                                    st.error("Username atau password salah. Silakan coba lagi.")
                            except Exception as exc:
                                st.error(f"Terjadi kesalahan saat verifikasi login: {exc}")
                            finally:
                                conn.close()

        with tab_register:
            with st.container(border=True):
                st.markdown("### Daftarkan kasir baru")
                st.caption("Buat akun kasir dalam hitungan detik.")
                reg_nama = st.text_input("Nama lengkap", key="reg_nama_input", placeholder="Nama Anda")
                reg_username = st.text_input("Username", key="reg_username_input", placeholder="Buat username")
                reg_password = st.text_input("Password", type="password", key="reg_pass_input", placeholder="Buat password")
                if st.button("Buat Akun Kasir →", key="btn_register_submit", type="primary", use_container_width=True):
                    if not reg_nama or not reg_username or not reg_password:
                        st.warning("Semua kolom wajib diisi.")
                    else:
                        conn = get_db_connection()
                        if conn:
                            try:
                                with conn.cursor() as cursor:
                                    cursor.execute("SELECT id FROM users WHERE username = %s", (reg_username.strip(),))
                                    if cursor.fetchone():
                                        st.error(f"Username '{reg_username.strip()}' sudah terdaftar.")
                                    else:
                                        cursor.execute(
                                            "INSERT INTO users (nama, username, password) VALUES (%s, %s, %s)",
                                            (reg_nama.strip(), reg_username.strip(), hash_password(reg_password)),
                                        )
                                        conn.commit()
                                        st.success("Akun berhasil dibuat! Silakan masuk melalui tab Masuk Akun.")
                            except Exception as exc:
                                conn.rollback()
                                st.error(f"Gagal melakukan pendaftaran: {exc}")
                            finally:
                                conn.close()

        st.markdown(
            """
            <div class="noir-bento-grid">
                <div class="noir-bento-card">
                    <div class="noir-bento-icon">⚡</div>
                    <div class="noir-bento-title">Checkout Instan</div>
                    <div class="noir-bento-desc">Proses pesanan pelanggan cepat dengan keranjang real-time.</div>
                </div>
                <div class="noir-bento-card">
                    <div class="noir-bento-icon" style="color:#60a5fa;">🖨️</div>
                    <div class="noir-bento-title">Epson L3210 Ready</div>
                    <div class="noir-bento-desc">Cetak kartu pesanan otomatis langsung setelah konfirmasi.</div>
                </div>
                <div class="noir-bento-card">
                    <div class="noir-bento-icon" style="color:#facc15;">☁️</div>
                    <div class="noir-bento-title">Supabase Cloud</div>
                    <div class="noir-bento-desc">Riwayat transaksi aman, terpusat, dan siap ekspor CSV.</div>
                </div>
            </div>
            <div class="noir-footer-stroke">
                <span>KASIRPRO</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
