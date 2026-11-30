import html
import json
import os
import platform
import subprocess
import tempfile
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont
import streamlit as st
import streamlit.components.v1 as components


PRINTER_MODEL_LABEL = "Epson L3210 Series (Color Inkjet)"

CARD_THEMES = {
    "Aurora Indigo": {
        "header_grad": "linear-gradient(135deg, #312e81 0%, #4f46e5 52%, #ec4899 100%)",
        "soft_bg": "linear-gradient(135deg, #eef2ff 0%, #fdf2f8 100%)",
        "accent": "#4f46e5",
        "accent_soft": "#e0e7ff",
        "border": "#c7d2fe",
    },
    "Emerald Fresh": {
        "header_grad": "linear-gradient(135deg, #064e3b 0%, #059669 52%, #06b6d4 100%)",
        "soft_bg": "linear-gradient(135deg, #ecfdf5 0%, #ecfeff 100%)",
        "accent": "#059669",
        "accent_soft": "#d1fae5",
        "border": "#a7f3d0",
    },
    "Sunset Coral": {
        "header_grad": "linear-gradient(135deg, #7c2d12 0%, #ea580c 50%, #db2777 100%)",
        "soft_bg": "linear-gradient(135deg, #fff7ed 0%, #fdf2f8 100%)",
        "accent": "#ea580c",
        "accent_soft": "#ffedd5",
        "border": "#fed7aa",
    },
}


def rupiah(value: int | float) -> str:
    return f"Rp {value:,.0f}".replace(",", ".")


@st.cache_data(ttl=20, show_spinner=False)
def detect_epson_l3210() -> dict:
    """Deteksi printer Epson L3210 pada sistem Windows jika tersedia."""
    info = {
        "found": False,
        "name": "EPSON L3210 Series",
        "status": "Siap via Dialog Cetak Browser",
        "all_printers": [],
        "os": platform.system(),
    }
    if platform.system() != "Windows":
        return info

    try:
        res = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-Printer | Select-Object Name, PrinterStatus, DriverName | ConvertTo-Json -Compress",
            ],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if res.returncode != 0 or not res.stdout.strip():
            return info

        raw = json.loads(res.stdout.strip())
        printers = raw if isinstance(raw, list) else [raw]
        names = [p.get("Name", "") for p in printers if p.get("Name")]
        info["all_printers"] = names

        for p in printers:
            pname = str(p.get("Name", ""))
            driver = str(p.get("DriverName", ""))
            if "l3210" in pname.lower() or "l3210" in driver.lower():
                info["found"] = True
                info["name"] = pname
                info["status"] = "Terdeteksi & Siap Cetak"
                return info

        for p in printers:
            pname = str(p.get("Name", ""))
            if "epson" in pname.lower():
                info["found"] = True
                info["name"] = pname
                info["status"] = "Printer Epson Terdeteksi"
                return info
    except Exception:
        pass
    return info


def _barcode_svg(code: str) -> str:
    """Membuat SVG barcode dekoratif deterministik dari kode pesanan."""
    bars = []
    x = 4
    seed_str = code or "KASIRPRO"
    for idx, ch in enumerate(seed_str * 3):
        val = ord(ch) + idx * 7
        width = 2 + (val % 3)
        gap = 2 + ((val >> 2) % 2)
        if x + width > 176:
            break
        bars.append(f'<rect x="{x}" y="2" width="{width}" height="28" rx="1" fill="#1e293b"/>')
        x += width + gap
    return (
        f'<svg width="180" height="32" viewBox="0 0 180 32" xmlns="http://www.w3.org/2000/svg">'
        f'{"".join(bars)}</svg>'
    )


def build_order_card_html(
    order: dict,
    paper_size: str = "A4",
    card_theme: str = "Aurora Indigo",
    printer_name: str = "EPSON L3210 Series",
    include_print_toolbar: bool = False,
    auto_print: bool = False,
) -> str:
    """Bangun HTML Kartu Pesanan berwarna yang menarik untuk layar & cetak Epson L3210."""
    theme = CARD_THEMES.get(card_theme, CARD_THEMES["Aurora Indigo"])
    page_css = "@page { size: A4 portrait; margin: 12mm; }" if paper_size == "A4" else "@page { size: A5 portrait; margin: 8mm; }"
    card_max_w = "700px" if paper_size == "A4" else "520px"

    order_code = html.escape(str(order.get("order_code", "KP-0001")))
    tanggal = html.escape(str(order.get("tanggal", datetime.now().strftime("%d %b %Y"))))
    waktu = html.escape(str(order.get("waktu", datetime.now().strftime("%H:%M"))))
    pelanggan = html.escape(str(order.get("pelanggan", "Pelanggan Umum")))
    kasir = html.escape(str(order.get("kasir", "Kasir")))
    metode = html.escape(str(order.get("metode_pembayaran", "Tunai / Cash")))
    status = html.escape(str(order.get("status", "PESANAN DIKONFIRMASI")))
    printer_label = html.escape(str(printer_name or "EPSON L3210 Series"))
    items = order.get("items", [])

    total_qty = sum(int(it.get("qty", 0)) for it in items)
    total_harga = sum(int(it.get("subtotal", int(it.get("price", 0)) * int(it.get("qty", 0)))) for it in items)

    cat_colors = {
        "Makanan & Minuman": ("#fef3c7", "#b45309"),
        "Sembako": ("#d1fae5", "#047857"),
        "Fashion": ("#fce7f3", "#be185d"),
        "Elektronik": ("#dbeafe", "#1d4ed8"),
        "Perawatan": ("#ccfbf1", "#0f766e"),
    }

    rows_html = []
    for idx, item in enumerate(items, start=1):
        name = html.escape(str(item.get("name", "Produk")))
        cat = str(item.get("category", "Umum"))
        bg_c, tx_c = cat_colors.get(cat, ("#e0e7ff", "#4338ca"))
        price = int(item.get("price", 0))
        qty = int(item.get("qty", 1))
        subtotal = int(item.get("subtotal", price * qty))
        row_bg = "#ffffff" if idx % 2 == 1 else "#f8fafc"
        rows_html.append(
            f"""
            <tr style="background:{row_bg};">
                <td style="padding:11px 12px;border-bottom:1px solid #e2e8f0;font-weight:700;color:#0f172a;">
                    <div>{name}</div>
                    <span style="display:inline-block;margin-top:3px;padding:2px 8px;border-radius:999px;font-size:10px;font-weight:700;background:{bg_c};color:{tx_c};">{html.escape(cat)}</span>
                </td>
                <td style="padding:11px 10px;border-bottom:1px solid #e2e8f0;text-align:right;color:#475569;font-family:'JetBrains Mono',monospace;font-size:12px;">
                    {rupiah(price)}
                </td>
                <td style="padding:11px 10px;border-bottom:1px solid #e2e8f0;text-align:center;">
                    <span style="display:inline-block;padding:3px 10px;border-radius:999px;background:{theme['accent_soft']};color:{theme['accent']};font-weight:800;font-size:12px;">× {qty}</span>
                </td>
                <td style="padding:11px 12px;border-bottom:1px solid #e2e8f0;text-align:right;font-weight:800;color:#0f172a;font-family:'JetBrains Mono',monospace;font-size:13px;">
                    {rupiah(subtotal)}
                </td>
            </tr>
            """
        )

    toolbar_html = ""
    if include_print_toolbar:
        toolbar_html = f"""
        <div class="no-print toolbar">
            <div class="toolbar-info">
                <span class="printer-dot"></span>
                <span>Siap Cetak: <strong>{printer_label}</strong> • Ukuran <strong>{html.escape(paper_size)}</strong></span>
            </div>
            <button class="print-btn" onclick="printOrderCard()">
                🖨️ Cetak Kartu ke Epson L3210
            </button>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Kartu Pesanan {order_code} - KasirPro</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700;800&display=swap');
  {page_css}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    margin: 0;
    padding: 14px;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    background: transparent;
    color: #0f172a;
  }}
  .toolbar {{
    max-width: {card_max_w};
    margin: 0 auto 14px auto;
    padding: 12px 16px;
    border-radius: 16px;
    background: #0f172a;
    color: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    box-shadow: 0 10px 25px rgba(15, 23, 42, 0.22);
    flex-wrap: wrap;
  }}
  .toolbar-info {{
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 13px;
  }}
  .printer-dot {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.25);
  }}
  .print-btn {{
    border: none;
    cursor: pointer;
    padding: 10px 18px;
    border-radius: 12px;
    font-family: inherit;
    font-size: 13px;
    font-weight: 800;
    color: #ffffff;
    background: {theme['header_grad']};
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.35);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }}
  .print-btn:hover {{
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(79, 70, 229, 0.45);
  }}
  .order-card {{
    max-width: {card_max_w};
    margin: 0 auto;
    background: #ffffff;
    border-radius: 24px;
    border: 2px solid {theme['border']};
    overflow: hidden;
    box-shadow: 0 20px 45px rgba(15, 23, 42, 0.14);
  }}
  .card-header {{
    background: {theme['header_grad']};
    color: #ffffff;
    padding: 22px 26px;
    position: relative;
  }}
  .header-top {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .brand-row {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .brand-badge {{
    width: 46px;
    height: 46px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.2);
    border: 1px solid rgba(255, 255, 255, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
  }}
  .brand-title {{
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -0.02em;
  }}
  .brand-sub {{
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    opacity: 0.9;
    font-weight: 700;
  }}
  .status-pill {{
    background: rgba(16, 185, 129, 0.22);
    border: 1px solid rgba(167, 243, 208, 0.65);
    color: #ecfdf5;
    padding: 6px 13px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.06em;
  }}
  .order-meta-bar {{
    margin-top: 16px;
    padding-top: 14px;
    border-top: 1px dashed rgba(255, 255, 255, 0.3);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 12.5px;
  }}
  .order-code-chip {{
    font-family: 'JetBrains Mono', monospace;
    font-weight: 800;
    font-size: 14px;
    background: rgba(255, 255, 255, 0.18);
    padding: 4px 12px;
    border-radius: 10px;
  }}
  .card-body {{
    padding: 22px 26px;
  }}
  .info-grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }}
  .info-box {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 11px 14px;
  }}
  .info-label {{
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748b;
    font-weight: 700;
    margin-bottom: 3px;
  }}
  .info-val {{
    font-size: 13.5px;
    font-weight: 800;
    color: #0f172a;
  }}
  .items-wrap {{
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    overflow: hidden;
    margin-bottom: 18px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }}
  thead th {{
    background: {theme['soft_bg']};
    color: #334155;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-weight: 800;
    padding: 10px 12px;
    border-bottom: 1px solid {theme['border']};
    text-align: left;
  }}
  .summary-card {{
    background: {theme['soft_bg']};
    border: 1.5px solid {theme['border']};
    border-radius: 18px;
    padding: 16px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
  }}
  .summary-left {{
    font-size: 12.5px;
    color: #475569;
    line-height: 1.6;
  }}
  .summary-total-label {{
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {theme['accent']};
    font-weight: 800;
    text-align: right;
  }}
  .summary-total-val {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px;
    font-weight: 800;
    color: #0f172a;
  }}
  .card-footer {{
    margin-top: 18px;
    padding-top: 14px;
    border-top: 2px dashed #cbd5e1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .footer-note {{
    font-size: 11.5px;
    color: #64748b;
    line-height: 1.5;
  }}
  @media print {{
    body {{
      padding: 0;
      background: #ffffff !important;
    }}
    .no-print {{
      display: none !important;
    }}
    .order-card {{
      box-shadow: none !important;
      max-width: 100% !important;
      border-width: 1.5px !important;
    }}
  }}
</style>
</head>
<body>
  {toolbar_html}
  <div class="order-card" id="printable-order-card">
    <div class="card-header">
      <div class="header-top">
        <div class="brand-row">
          <div class="brand-badge">🛍️</div>
          <div>
            <div class="brand-title">KasirPro Store</div>
            <div class="brand-sub">Kartu Pesanan Resmi • Official Receipt Card</div>
          </div>
        </div>
        <div class="status-pill">✓ {status}</div>
      </div>
      <div class="order-meta-bar">
        <span class="order-code-chip">{order_code}</span>
        <span>📅 {tanggal} &nbsp;•&nbsp; 🕒 {waktu} WIB</span>
      </div>
    </div>

    <div class="card-body">
      <div class="info-grid">
        <div class="info-box">
          <div class="info-label">Nama Pelanggan</div>
          <div class="info-val">👤 {pelanggan}</div>
        </div>
        <div class="info-box">
          <div class="info-label">Kasir Bertugas</div>
          <div class="info-val">🪪 {kasir}</div>
        </div>
        <div class="info-box">
          <div class="info-label">Metode Pembayaran</div>
          <div class="info-val">💳 {metode}</div>
        </div>
        <div class="info-box">
          <div class="info-label">Perangkat Cetak</div>
          <div class="info-val">🖨️ {printer_label}</div>
        </div>
      </div>

      <div class="items-wrap">
        <table>
          <thead>
            <tr>
              <th>Produk & Kategori</th>
              <th style="text-align:right;">Harga</th>
              <th style="text-align:center;">Qty</th>
              <th style="text-align:right;">Subtotal</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>
      </div>

      <div class="summary-card">
        <div class="summary-left">
          <div>Total Item: <strong>{total_qty} pcs</strong> ({len(items)} jenis produk)</div>
          <div>Status Pembayaran: <strong style="color:#059669;">Lunas & Dikonfirmasi</strong></div>
        </div>
        <div>
          <div class="summary-total-label">Total Pembayaran</div>
          <div class="summary-total-val">{rupiah(total_harga)}</div>
        </div>
      </div>

      <div class="card-footer">
        <div class="footer-note">
          <strong>Terima kasih telah berbelanja!</strong><br />
          Simpan kartu pesanan ini sebagai bukti transaksi resmi.<br />
          Dioptimalkan untuk cetak warna <strong>{printer_label}</strong>.
        </div>
        <div>{_barcode_svg(order_code)}</div>
      </div>
    </div>
  </div>

  <script>
    function printOrderCard(isAuto = false) {{
      if (isAuto) {{
        window.focus();
        window.print();
        return;
      }}
      const cardEl = document.getElementById('printable-order-card');
      const win = window.open('', '_blank', 'width=860,height=920');
      if (win) {{
        const styles = Array.from(document.querySelectorAll('style')).map(s => s.outerHTML).join('');
        win.document.open();
        win.document.write('<!DOCTYPE html><html><head><title>Cetak Kartu Pesanan {order_code}</title>' + styles + '</head><body>' + cardEl.outerHTML + '</body></html>');
        win.document.close();
        win.focus();
        setTimeout(() => {{
          win.print();
        }}, 350);
      }} else {{
        window.focus();
        window.print();
      }}
    }}
    {"(function(){ const run = () => setTimeout(() => printOrderCard(true), 250); if (document.readyState === 'complete') { run(); } else { window.addEventListener('load', run); } })();" if auto_print else ""}
  </script>
</body>
</html>"""


def _load_font(size: int, bold: bool = False):
    candidates = (
        ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    )
    for fname in candidates:
        try:
            return ImageFont.truetype(fname, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def render_order_card_image(order: dict, output_path: str, card_theme: str = "Aurora Indigo") -> str:
    """Buat gambar Kartu Pesanan berwarna resolusi tinggi (PNG) untuk cetak langsung ke Epson L3210."""
    items = order.get("items", [])
    width = 1100
    height = max(1150, 760 + len(items) * 86)
    img = Image.new("RGB", (width, height), "#ffffff")
    draw = ImageDraw.Draw(img)

    # Palet warna tema
    if card_theme == "Emerald Fresh":
        c_start, c_end, accent, soft_bg, border_c = (6, 78, 59), (6, 182, 212), "#059669", "#ecfdf5", "#a7f3d0"
    elif card_theme == "Sunset Coral":
        c_start, c_end, accent, soft_bg, border_c = (124, 45, 18), (219, 39, 119), "#ea580c", "#fff7ed", "#fed7aa"
    else:
        c_start, c_end, accent, soft_bg, border_c = (49, 46, 129), (236, 72, 153), "#4f46e5", "#eef2ff", "#c7d2fe"

    pad = 40
    card_rect = [pad, pad, width - pad, height - pad]
    draw.rounded_rectangle(card_rect, radius=32, fill="#ffffff", outline=border_c, width=4)

    # Header gradien
    header_h = 210
    for y in range(pad, pad + header_h):
        t = (y - pad) / max(1, header_h - 1)
        r = int(c_start[0] + (c_end[0] - c_start[0]) * t)
        g = int(c_start[1] + (c_end[1] - c_start[1]) * t)
        b = int(c_start[2] + (c_end[2] - c_start[2]) * t)
        draw.line([(pad + 4, y), (width - pad - 4, y)], fill=(r, g, b))

    f_title = _load_font(40, bold=True)
    f_sub = _load_font(20, bold=True)
    f_lg = _load_font(26, bold=True)
    f_md = _load_font(22, bold=False)
    f_md_b = _load_font(22, bold=True)
    f_sm = _load_font(18, bold=False)

    order_code = str(order.get("order_code", "KP-0001"))
    tanggal = str(order.get("tanggal", datetime.now().strftime("%d %b %Y")))
    waktu = str(order.get("waktu", datetime.now().strftime("%H:%M")))
    pelanggan = str(order.get("pelanggan", "Pelanggan Umum"))
    kasir = str(order.get("kasir", "Kasir"))
    metode = str(order.get("metode_pembayaran", "Tunai / Cash"))

    draw.text((pad + 36, pad + 32), "KasirPro Store", fill="#ffffff", font=f_title)
    draw.text((pad + 36, pad + 84), "KARTU PESANAN RESMI • EPSON L3210", fill="#e0e7ff", font=f_sub)
    draw.rounded_rectangle([width - pad - 290, pad + 34, width - pad - 32, pad + 82], radius=22, fill="#10b981")
    draw.text((width - pad - 268, pad + 45), "PESANAN DIKONFIRMASI", fill="#ffffff", font=f_sm)

    draw.text((pad + 36, pad + 145), f"Kode: {order_code}", fill="#ffffff", font=f_lg)
    draw.text((width - pad - 320, pad + 148), f"{tanggal}  |  {waktu} WIB", fill="#f8fafc", font=f_md)

    # Grid Info
    y_cur = pad + header_h + 28
    box_w = (width - pad * 2 - 72 - 20) // 2
    info_boxes = [
        ("NAMA PELANGGAN", pelanggan),
        ("KASIR BERTUGAS", kasir),
        ("METODE PEMBAYARAN", metode),
        ("PERANGKAT CETAK", "EPSON L3210 Series"),
    ]
    for idx, (lbl, val) in enumerate(info_boxes):
        col = idx % 2
        row = idx // 2
        bx = pad + 36 + col * (box_w + 20)
        by = y_cur + row * 98
        draw.rounded_rectangle([bx, by, bx + box_w, by + 84], radius=16, fill="#f8fafc", outline="#e2e8f0", width=2)
        draw.text((bx + 18, by + 14), lbl, fill="#64748b", font=f_sm)
        draw.text((bx + 18, by + 42), val[:30], fill="#0f172a", font=f_md_b)

    y_cur += 216
    # Header Tabel
    draw.rounded_rectangle([pad + 36, y_cur, width - pad - 36, y_cur + 52], radius=12, fill=soft_bg, outline=border_c, width=2)
    draw.text((pad + 54, y_cur + 14), "PRODUK", fill="#334155", font=f_sm)
    draw.text((pad + 520, y_cur + 14), "HARGA", fill="#334155", font=f_sm)
    draw.text((pad + 710, y_cur + 14), "QTY", fill="#334155", font=f_sm)
    draw.text((pad + 830, y_cur + 14), "SUBTOTAL", fill="#334155", font=f_sm)
    y_cur += 62

    total_qty = 0
    total_harga = 0
    for idx, it in enumerate(items):
        qty = int(it.get("qty", 1))
        price = int(it.get("price", 0))
        sub = int(it.get("subtotal", price * qty))
        total_qty += qty
        total_harga += sub
        row_fill = "#ffffff" if idx % 2 == 0 else "#f8fafc"
        draw.rectangle([pad + 36, y_cur, width - pad - 36, y_cur + 74], fill=row_fill, outline="#e2e8f0", width=1)
        draw.text((pad + 54, y_cur + 12), str(it.get("name", "Produk"))[:32], fill="#0f172a", font=f_md_b)
        draw.text((pad + 54, y_cur + 42), str(it.get("category", "")), fill=accent, font=f_sm)
        draw.text((pad + 520, y_cur + 24), rupiah(price), fill="#475569", font=f_md)
        draw.text((pad + 715, y_cur + 24), f"x {qty}", fill=accent, font=f_md_b)
        draw.text((pad + 830, y_cur + 24), rupiah(sub), fill="#0f172a", font=f_md_b)
        y_cur += 76

    y_cur += 22
    # Summary Card
    draw.rounded_rectangle([pad + 36, y_cur, width - pad - 36, y_cur + 110], radius=20, fill=soft_bg, outline=border_c, width=3)
    draw.text((pad + 60, y_cur + 24), f"Total Item: {total_qty} pcs ({len(items)} produk)", fill="#334155", font=f_md)
    draw.text((pad + 60, y_cur + 58), "Status: Lunas & Dikonfirmasi", fill="#059669", font=f_md_b)
    draw.text((width - pad - 340, y_cur + 18), "TOTAL PEMBAYARAN", fill=accent, font=f_sm)
    draw.text((width - pad - 340, y_cur + 48), rupiah(total_harga), fill="#0f172a", font=f_title)

    y_cur += 135
    draw.text((pad + 54, y_cur), "Terima kasih telah berbelanja di KasirPro Store! • Dicetak via Epson L3210", fill="#64748b", font=f_sm)

    img.save(output_path, "PNG")
    return output_path


def print_image_to_windows_printer(image_path: str, printer_name: str) -> tuple[bool, str]:
    """Kirim gambar kartu pesanan langsung ke antrean printer Windows (Epson L3210)."""
    if platform.system() != "Windows":
        return False, "Cetak langsung Windows hanya tersedia di OS Windows."

    safe_img = image_path.replace("'", "''")
    safe_prt = printer_name.replace("'", "''")
    ps_script = f"""
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Image]::FromFile('{safe_img}')
$pd = New-Object System.Drawing.Printing.PrintDocument
$pd.PrinterSettings.PrinterName = '{safe_prt}'
if (-not $pd.PrinterSettings.IsValid) {{
    throw "Printer tidak valid: {safe_prt}"
}}
$pd.DocumentName = 'Kartu Pesanan KasirPro'
$pd.add_PrintPage({{
    param($sender, $e)
    $bounds = $e.MarginBounds
    $ratio = [Math]::Min($bounds.Width / $img.Width, $bounds.Height / $img.Height)
    $w = [int]($img.Width * $ratio)
    $h = [int]($img.Height * $ratio)
    $x = $bounds.Left + [int](($bounds.Width - $w) / 2)
    $y = $bounds.Top
    $e.Graphics.DrawImage($img, $x, $y, $w, $h)
    $e.HasMorePages = $false
}})
$pd.Print()
$img.Dispose()
"""
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if res.returncode == 0:
            return True, f"Berhasil dikirim ke printer {printer_name}"
        return False, (res.stderr or res.stdout or "Gagal mencetak ke printer").strip()
    except Exception as exc:
        return False, str(exc)


def auto_print_to_l3210(order: dict, card_theme: str = "Aurora Indigo") -> tuple[bool, str]:
    """Cetak otomatis ke printer Epson L3210 Windows jika terdeteksi."""
    printer_info = detect_epson_l3210()
    if not printer_info.get("found"):
        return False, "Printer Epson L3210 belum terdeteksi di Windows; membuka dialog cetak browser."

    tmp_path = os.path.join(tempfile.gettempdir(), f"kasirpro_{order.get('order_code', 'order')}.png")
    try:
        render_order_card_image(order, tmp_path, card_theme=card_theme)
        ok, msg = print_image_to_windows_printer(tmp_path, printer_info["name"])
        return ok, msg
    except Exception as exc:
        return False, f"Gagal cetak otomatis: {exc}"


def render_printable_order_card(
    order: dict,
    key_prefix: str = "order",
    default_height: int = 720,
    auto_print: bool = False,
):
    """Tampilkan preview Kartu Pesanan + kontrol ukuran kertas & tema untuk Epson L3210."""
    printer_info = detect_epson_l3210()

    c_paper, c_theme, c_dl = st.columns([1, 1, 1], gap="medium")
    with c_paper:
        paper_size = st.selectbox(
            "Ukuran Kertas (Epson L3210)",
            ["A4", "A5"],
            index=0,
            key=f"{key_prefix}_paper",
        )
    with c_theme:
        card_theme = st.selectbox(
            "Tema Warna Kartu",
            list(CARD_THEMES.keys()),
            index=0,
            key=f"{key_prefix}_theme",
        )

    preview_html = build_order_card_html(
        order,
        paper_size=paper_size,
        card_theme=card_theme,
        printer_name=printer_info["name"],
        include_print_toolbar=True,
        auto_print=auto_print,
    )
    download_html = build_order_card_html(
        order,
        paper_size=paper_size,
        card_theme=card_theme,
        printer_name=printer_info["name"],
        include_print_toolbar=False,
    )

    with c_dl:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        st.download_button(
            "⬇️ Unduh Kartu (.html)",
            data=download_html.encode("utf-8"),
            file_name=f"Kartu_Pesanan_{order.get('order_code', 'KP')}.html",
            mime="text/html",
            use_container_width=True,
            key=f"{key_prefix}_dl_btn",
        )

    dynamic_height = max(default_height, 560 + len(order.get("items", [])) * 54)
    components.html(preview_html, height=dynamic_height, scrolling=True)


def render_printer_hub(user_name: str):
    """Halaman khusus pengaturan & uji cetak Printer Epson L3210."""
    printer_info = detect_epson_l3210()
    status_color = "#10b981" if printer_info["found"] else "#f59e0b"
    status_badge = "Terhubung / Terdeteksi" if printer_info["found"] else "Mode Print Browser (Siap)"

    with st.container(border=True):
        c1, c2 = st.columns([1.6, 1], vertical_alignment="center")
        with c1:
            st.markdown(f"### 🖨️ {PRINTER_MODEL_LABEL}")
            st.caption(
                f"Status: **{printer_info['status']}** • Target Printer: `{printer_info['name']}`"
            )
        with c2:
            st.markdown(
                f'<div style="text-align:right;"><span style="display:inline-block;padding:7px 14px;border-radius:999px;'
                f'background:rgba(16,185,129,0.14);border:1px solid {status_color};color:{status_color};'
                f'font-weight:800;font-size:12px;">● {status_badge}</span></div>',
                unsafe_allow_html=True,
            )

        if printer_info["all_printers"]:
            st.caption("Printer terdeteksi di sistem: " + ", ".join(f"`{p}`" for p in printer_info["all_printers"]))
        else:
            st.info(
                "Saat menekan tombol **Cetak Kartu ke Epson L3210**, pilih **EPSON L3210 Series** pada dialog cetak browser "
                "dan pastikan opsi **Background graphics / Grafis latar belakang** aktif agar warna kartu tercetak penuh."
            )

    last_order = st.session_state.get("last_confirmed_order")
    if last_order:
        st.markdown("#### 🧾 Kartu Pesanan Terakhir Siap Cetak")
        render_printable_order_card(last_order, key_prefix="hub_last_order")
    else:
        st.markdown("#### 🎨 Uji Cetak Kartu Pesanan (Sample Preview)")
        sample_order = {
            "order_code": "KP-TEST-L3210",
            "tanggal": datetime.now().strftime("%d %b %Y"),
            "waktu": datetime.now().strftime("%H:%M"),
            "pelanggan": "Contoh Pelanggan",
            "kasir": user_name,
            "metode_pembayaran": "QRIS",
            "status": "CONTOH KARTU CETAK",
            "items": [
                {"name": "Kopi Susu Gula Aren", "category": "Makanan & Minuman", "price": 18000, "qty": 2, "subtotal": 36000},
                {"name": "Croissant Butter", "category": "Makanan & Minuman", "price": 16000, "qty": 1, "subtotal": 16000},
                {"name": "Totebag Kanvas", "category": "Fashion", "price": 45000, "qty": 1, "subtotal": 45000},
            ],
        }
        render_printable_order_card(sample_order, key_prefix="hub_sample_order")
