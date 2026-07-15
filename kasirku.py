import streamlit as st
import pandas as pd
from datetime import datetime
import json

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="KasirKu – Kasir Digital",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 🎨 PALET WARNA — UBAH DI SINI SAJA ───────────────────────────────────────
# Cukup ganti nilai hex di bawah, seluruh tampilan akan ikut berubah.
WARNA_AKSEN       = "#e94560"   # warna utama/aksen (tombol, border, harga, garis judul)
WARNA_BG_GELAP_1  = "#1a1a2e"   # background sidebar
WARNA_BG_GELAP_2  = "#16213e"   # background kartu (menu, metric, order)
WARNA_BG_GELAP_3  = "#0f3460"   # background sekunder / border kartu
WARNA_TEKS_TERANG = "#f1f5f9"   # warna teks utama (putih kebiruan)
WARNA_TEKS_ABU    = "#94a3b8"   # warna teks label/secondary
WARNA_TEKS_MUTED  = "#64748b"   # warna teks kategori/caption kecil

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', sans-serif;
}}

/* ---- sidebar ---- */
[data-testid="stSidebar"] {{
    background: {WARNA_BG_GELAP_1};
}}
[data-testid="stSidebar"] * {{
    color: #e2e8f0 !important;
}}

/* Teks yang diketik/dipilih di dalam kotak input sidebar (nama pelanggan,
   nomor meja, nominal bayar, nominal custom) dibuat hitam agar mudah dibaca
   di atas background putih input, sementara label tetap terang. */
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] * {{
    color: #000000 !important;
}}
[data-testid="stSidebar"] input::placeholder {{
    color: #555555 !important;
}}

/* ---- metric cards ---- */
.metric-card {{
    background: linear-gradient(135deg, {WARNA_BG_GELAP_2}, {WARNA_BG_GELAP_3});
    border: 1px solid {WARNA_AKSEN};
    border-radius: 12px;
    padding: 18px 22px;
    text-align: center;
    margin-bottom: 10px;
}}
.metric-card .label {{
    font-size: 12px;
    color: {WARNA_TEKS_ABU};
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
}}
.metric-card .value {{
    font-size: 28px;
    font-weight: 800;
    color: #f8fafc;
}}
.metric-card .accent {{ color: {WARNA_AKSEN}; }}

/* ---- menu item cards ---- */
.menu-card {{
    background: {WARNA_BG_GELAP_2};
    border: 1px solid {WARNA_BG_GELAP_3};
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 8px;
    transition: border-color .2s;
}}
.menu-card:hover {{ border-color: {WARNA_AKSEN}; }}
.menu-card .item-name {{ font-weight: 700; color: {WARNA_TEKS_TERANG}; font-size: 15px; }}
.menu-card .item-price {{ color: {WARNA_AKSEN}; font-weight: 600; font-size: 14px; }}
.menu-card .item-cat {{
    font-size: 11px; color: {WARNA_TEKS_MUTED};
    background: {WARNA_BG_GELAP_3}; border-radius: 20px;
    padding: 2px 8px; display: inline-block;
}}

/* ---- order table ---- */
.order-row {{
    background: {WARNA_BG_GELAP_2};
    border: 1px solid {WARNA_BG_GELAP_3};
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}

/* ---- receipt ---- */
.receipt {{
    background: #fff;
    color: {WARNA_BG_GELAP_1};
    border-radius: 12px;
    padding: 28px 24px;
    font-family: 'Courier New', monospace;
    border: 2px dashed {WARNA_AKSEN};
    max-width: 380px;
    margin: 0 auto;
}}
.receipt h3 {{ color: {WARNA_AKSEN}; text-align: center; margin-bottom: 4px; }}
.receipt .divider {{ border-top: 1px dashed #ccc; margin: 10px 0; }}
.receipt .total-row {{ font-size: 18px; font-weight: 700; color: {WARNA_BG_GELAP_1}; }}

/* ---- buttons ---- */
.stButton > button {{
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}}

/* ---- section header ---- */
.section-header {{
    font-size: 20px;
    font-weight: 800;
    color: {WARNA_TEKS_TERANG};
    border-left: 4px solid {WARNA_AKSEN};
    padding-left: 12px;
    margin: 18px 0 12px;
}}

/* hide streamlit branding */
#MainMenu, footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)

# ── Data produk ───────────────────────────────────────────────────────────────
MENU = {
    "🍚 Makanan": [
        {"nama": "Nasi Goreng Spesial",    "harga": 25000},
        {"nama": "Mie Goreng Telur",        "harga": 20000},
        {"nama": "Ayam Bakar",              "harga": 30000},
        {"nama": "Soto Ayam",               "harga": 18000},
        {"nama": "Bakso Kuah",              "harga": 15000},
        {"nama": "Gado-Gado",               "harga": 17000},
        {"nama": "Nasi Uduk + Lauk",        "harga": 22000},
        {"nama": "Rendang Daging",          "harga": 35000},
    ],
    "🥤 Minuman": [
        {"nama": "Es Teh Manis",            "harga": 5000},
        {"nama": "Es Jeruk Segar",          "harga": 8000},
        {"nama": "Jus Alpukat",             "harga": 15000},
        {"nama": "Kopi Hitam",              "harga": 7000},
        {"nama": "Kopi Susu Kekinian",      "harga": 18000},
        {"nama": "Es Campur",               "harga": 12000},
        {"nama": "Teh Tarik",               "harga": 10000},
        {"nama": "Minuman Soda",            "harga": 9000},
    ],
    "🍰 Snack & Dessert": [
        {"nama": "Pisang Goreng (3 pcs)",   "harga": 10000},
        {"nama": "Roti Bakar Coklat",       "harga": 12000},
        {"nama": "Puding Coklat",           "harga": 8000},
        {"nama": "Es Krim Vanilla",         "harga": 10000},
    ],
}

# ── Session state ─────────────────────────────────────────────────────────────
if "keranjang" not in st.session_state:
    st.session_state.keranjang = {}   # {nama: {"harga": int, "qty": int}}
if "riwayat" not in st.session_state:
    st.session_state.riwayat = []
if "no_transaksi" not in st.session_state:
    st.session_state.no_transaksi = 1
if "nama_pelanggan" not in st.session_state:
    st.session_state.nama_pelanggan = ""
if "meja" not in st.session_state:
    st.session_state.meja = "1"

# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt_rp(angka: int) -> str:
    return f"Rp {angka:,.0f}".replace(",", ".")

def tambah_item(nama: str, harga: int):
    if nama in st.session_state.keranjang:
        st.session_state.keranjang[nama]["qty"] += 1
    else:
        st.session_state.keranjang[nama] = {"harga": harga, "qty": 1}

def kurang_item(nama: str):
    if nama in st.session_state.keranjang:
        st.session_state.keranjang[nama]["qty"] -= 1
        if st.session_state.keranjang[nama]["qty"] <= 0:
            del st.session_state.keranjang[nama]

def hapus_item(nama: str):
    if nama in st.session_state.keranjang:
        del st.session_state.keranjang[nama]

def total_belanja() -> int:
    return sum(v["harga"] * v["qty"] for v in st.session_state.keranjang.values())

def total_item() -> int:
    return sum(v["qty"] for v in st.session_state.keranjang.values())

def proses_bayar(bayar: int, diskon_pct: int, pajak_pct: int):
    subtotal = total_belanja()
    diskon   = int(subtotal * diskon_pct / 100)
    setelah_diskon = subtotal - diskon
    pajak    = int(setelah_diskon * pajak_pct / 100)
    total    = setelah_diskon + pajak
    kembalian = bayar - total
    waktu    = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    no_trx   = f"TRX-{st.session_state.no_transaksi:04d}"

    transaksi = {
        "no": no_trx,
        "waktu": waktu,
        "pelanggan": st.session_state.nama_pelanggan or "Umum",
        "meja": st.session_state.meja,
        "items": dict(st.session_state.keranjang),
        "subtotal": subtotal,
        "diskon": diskon,
        "pajak": pajak,
        "total": total,
        "bayar": bayar,
        "kembalian": kembalian,
    }
    st.session_state.riwayat.insert(0, transaksi)
    st.session_state.no_transaksi += 1
    st.session_state.keranjang = {}
    return transaksi

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🍽️ KasirKu")
    st.markdown("---")

    # Info pelanggan
    st.markdown("### 👤 Info Pelanggan")
    st.session_state.nama_pelanggan = st.text_input("Nama Pelanggan", value=st.session_state.nama_pelanggan, placeholder="Opsional")
    st.session_state.meja = st.selectbox("Nomor Meja", [str(i) for i in range(1, 21)] + ["Take Away"])

    st.markdown("---")

    # Promo / diskon & pajak
    st.markdown("### 🏷️ Promo & Pajak")
    diskon_pct = st.slider("Diskon (%)", 0, 50, 0, step=5)
    pajak_pct  = st.slider("Pajak / PPN (%)", 0, 15, 10, step=1)

    st.markdown("---")

    # Ringkasan cepat
    sub = total_belanja()
    disc = int(sub * diskon_pct / 100)
    after = sub - disc
    tax  = int(after * pajak_pct / 100)
    grand = after + tax

    st.markdown("### 🧾 Ringkasan")
    st.markdown(f"**Subtotal:** {fmt_rp(sub)}")
    if disc > 0:
        st.markdown(f"**Diskon {diskon_pct}%:** -{fmt_rp(disc)}")
    if pajak_pct > 0:
        st.markdown(f"**Pajak {pajak_pct}%:** +{fmt_rp(tax)}")
    st.markdown(f"### Total: **{fmt_rp(grand)}**")

    st.markdown("---")

    # Pembayaran
    st.markdown("### 💳 Pembayaran")
    metode = st.radio("Metode", ["Tunai", "QRIS / Transfer", "Kartu"])

    bayar_input = grand
    if metode == "Tunai":
        nominal_opts = [grand, 50000, 100000, 200000]
        nominal_opts = sorted(set(n for n in nominal_opts if n >= grand))
        bayar_str = st.selectbox("Nominal Bayar", [fmt_rp(n) for n in nominal_opts])
        bayar_input = nominal_opts[[fmt_rp(n) for n in nominal_opts].index(bayar_str)]
        bayar_custom = st.number_input("Atau masukkan nominal lain", min_value=0, step=1000, value=0)
        if bayar_custom > 0:
            bayar_input = bayar_custom
        if bayar_input >= grand and grand > 0:
            st.success(f"Kembalian: **{fmt_rp(bayar_input - grand)}**")
        elif grand > 0:
            st.error("Nominal kurang!")

    if st.button("✅ PROSES BAYAR", use_container_width=True, type="primary"):
        if not st.session_state.keranjang:
            st.error("Keranjang kosong!")
        elif metode == "Tunai" and bayar_input < grand:
            st.error("Nominal bayar kurang!")
        else:
            trx = proses_bayar(bayar_input if metode == "Tunai" else grand, diskon_pct, pajak_pct)
            st.session_state["last_trx"] = trx
            st.success("✅ Transaksi berhasil!")
            st.rerun()

    if st.button("🗑️ Kosongkan Keranjang", use_container_width=True):
        st.session_state.keranjang = {}
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("# 🍽️ KasirKu — Kasir Digital Restoran")

tab_menu, tab_keranjang, tab_struk, tab_riwayat, tab_laporan = st.tabs([
    "📋 Menu", "🛒 Keranjang", "🧾 Struk", "📜 Riwayat", "📊 Laporan"
])

# ─── TAB MENU ─────────────────────────────────────────────────────────────────
with tab_menu:
    # Stats row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-card">
            <div class="label">Item di Keranjang</div>
            <div class="value accent">{total_item()}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card">
            <div class="label">Subtotal</div>
            <div class="value">{fmt_rp(total_belanja())}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-card">
            <div class="label">Total Transaksi</div>
            <div class="value">{len(st.session_state.riwayat)}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        omset = sum(t["total"] for t in st.session_state.riwayat)
        st.markdown(f"""<div class="metric-card">
            <div class="label">Total Omset</div>
            <div class="value">{fmt_rp(omset)}</div>
        </div>""", unsafe_allow_html=True)

    # Filter pencarian
    st.markdown('<div class="section-header">Daftar Menu</div>', unsafe_allow_html=True)
    cari = st.text_input("🔍 Cari menu…", placeholder="Ketik nama menu")

    for kategori, items in MENU.items():
        filtered = [it for it in items if cari.lower() in it["nama"].lower()]
        if not filtered:
            continue
        st.markdown(f"#### {kategori}")
        cols = st.columns(2)
        for i, item in enumerate(filtered):
            with cols[i % 2]:
                qty = st.session_state.keranjang.get(item["nama"], {}).get("qty", 0)
                with st.container():
                    st.markdown(f"""<div class="menu-card">
                        <span class="item-cat">{kategori}</span>
                        <div class="item-name">{item['nama']}</div>
                        <div class="item-price">{fmt_rp(item['harga'])}</div>
                    </div>""", unsafe_allow_html=True)
                    bcol1, bcol2, bcol3 = st.columns([1, 1, 1])
                    with bcol1:
                        if st.button("➕", key=f"add_{item['nama']}", use_container_width=True):
                            tambah_item(item["nama"], item["harga"])
                            st.rerun()
                    with bcol2:
                        st.markdown(f"<p style='text-align:center;font-weight:700;padding-top:6px;color:{WARNA_TEKS_TERANG}'>{qty}</p>", unsafe_allow_html=True)
                    with bcol3:
                        if st.button("➖", key=f"min_{item['nama']}", use_container_width=True, disabled=qty == 0):
                            kurang_item(item["nama"])
                            st.rerun()

# ─── TAB KERANJANG ────────────────────────────────────────────────────────────
with tab_keranjang:
    st.markdown('<div class="section-header">Keranjang Belanja</div>', unsafe_allow_html=True)
    if not st.session_state.keranjang:
        st.info("Keranjang masih kosong. Tambahkan menu dari tab **📋 Menu**.")
    else:
        for nama, detail in list(st.session_state.keranjang.items()):
            c_name, c_qty, c_price, c_del = st.columns([4, 2, 2, 1])
            with c_name:
                st.markdown(f"**{nama}**")
            with c_qty:
                new_qty = st.number_input("", min_value=1, max_value=99,
                    value=detail["qty"], key=f"qty_{nama}", label_visibility="collapsed")
                if new_qty != detail["qty"]:
                    st.session_state.keranjang[nama]["qty"] = new_qty
                    st.rerun()
            with c_price:
                st.markdown(f"{fmt_rp(detail['harga'] * detail['qty'])}")
            with c_del:
                if st.button("✖", key=f"del_{nama}"):
                    hapus_item(nama)
                    st.rerun()
            st.divider()

        sub = total_belanja()
        st.markdown(f"### 🧾 Total: **{fmt_rp(sub)}**")
        st.caption("Atur diskon & pajak di sidebar, lalu klik **PROSES BAYAR**.")

# ─── TAB STRUK ────────────────────────────────────────────────────────────────
with tab_struk:
    st.markdown('<div class="section-header">Struk Terakhir</div>', unsafe_allow_html=True)
    trx = st.session_state.get("last_trx")
    if not trx:
        st.info("Belum ada transaksi. Proses pembayaran terlebih dahulu.")
    else:
        items_html = "".join(
            f"<tr><td>{n}</td><td style='text-align:center'>{d['qty']}</td>"
            f"<td style='text-align:right'>{fmt_rp(d['harga']*d['qty'])}</td></tr>"
            for n, d in trx["items"].items()
        )
        diskon_html = f"<tr><td colspan='2'>Diskon</td><td style='text-align:right'>-{fmt_rp(trx['diskon'])}</td></tr>" if trx["diskon"] else ""
        st.markdown(f"""
        <div class="receipt">
            <h3>🍽️ KasirKu</h3>
            <p style="text-align:center;color:#555;font-size:12px">Restoran Digital</p>
            <div class="divider"></div>
            <p><b>No. Transaksi:</b> {trx['no']}<br>
               <b>Waktu:</b> {trx['waktu']}<br>
               <b>Pelanggan:</b> {trx['pelanggan']}<br>
               <b>Meja:</b> {trx['meja']}</p>
            <div class="divider"></div>
            <table width="100%" style="font-size:13px">
              <tr style="color:#888"><th align="left">Item</th><th>Qty</th><th align="right">Subtotal</th></tr>
              {items_html}
            </table>
            <div class="divider"></div>
            <table width="100%" style="font-size:13px">
              <tr><td colspan="2">Subtotal</td><td align="right">{fmt_rp(trx['subtotal'])}</td></tr>
              {diskon_html}
              <tr><td colspan="2">Pajak</td><td align="right">+{fmt_rp(trx['pajak'])}</td></tr>
            </table>
            <div class="divider"></div>
            <table width="100%" class="total-row">
              <tr><td colspan="2"><b>TOTAL</b></td><td align="right"><b>{fmt_rp(trx['total'])}</b></td></tr>
              <tr style="font-size:13px"><td colspan="2">Bayar</td><td align="right">{fmt_rp(trx['bayar'])}</td></tr>
              <tr style="font-size:13px"><td colspan="2">Kembalian</td><td align="right"><b>{fmt_rp(trx['kembalian'])}</b></td></tr>
            </table>
            <div class="divider"></div>
            <p style="text-align:center;font-size:12px;color:#555">Terima kasih sudah berkunjung!<br>Sampai jumpa lagi 😊</p>
        </div>
        """, unsafe_allow_html=True)

# ─── TAB RIWAYAT ──────────────────────────────────────────────────────────────
with tab_riwayat:
    st.markdown('<div class="section-header">Riwayat Transaksi</div>', unsafe_allow_html=True)
    if not st.session_state.riwayat:
        st.info("Belum ada transaksi.")
    else:
        for t in st.session_state.riwayat:
            with st.expander(f"🧾 {t['no']} — {t['waktu']} | Meja {t['meja']} | {fmt_rp(t['total'])}"):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**Pelanggan:** {t['pelanggan']}")
                    st.markdown(f"**Subtotal:** {fmt_rp(t['subtotal'])}")
                    st.markdown(f"**Diskon:** {fmt_rp(t['diskon'])}")
                with col_b:
                    st.markdown(f"**Pajak:** {fmt_rp(t['pajak'])}")
                    st.markdown(f"**Total:** {fmt_rp(t['total'])}")
                    st.markdown(f"**Kembalian:** {fmt_rp(t['kembalian'])}")
                df = pd.DataFrame([
                    {"Menu": n, "Qty": d["qty"], "Harga Satuan": fmt_rp(d["harga"]),
                     "Subtotal": fmt_rp(d["harga"] * d["qty"])}
                    for n, d in t["items"].items()
                ])
                st.dataframe(df, use_container_width=True, hide_index=True)

# ─── TAB LAPORAN ──────────────────────────────────────────────────────────────
with tab_laporan:
    st.markdown('<div class="section-header">Laporan Penjualan</div>', unsafe_allow_html=True)
    if not st.session_state.riwayat:
        st.info("Belum ada data transaksi untuk ditampilkan.")
    else:
        # KPI
        omset_total = sum(t["total"] for t in st.session_state.riwayat)
        rata_rata   = omset_total // len(st.session_state.riwayat)
        item_terjual = sum(
            d["qty"] for t in st.session_state.riwayat for d in t["items"].values()
        )
        k1, k2, k3 = st.columns(3)
        k1.metric("💰 Total Omset", fmt_rp(omset_total))
        k2.metric("🧾 Jumlah Transaksi", len(st.session_state.riwayat))
        k3.metric("🍽️ Item Terjual", item_terjual)
        st.markdown(f"**Rata-rata per transaksi:** {fmt_rp(rata_rata)}")
        st.divider()

        # Menu terlaris
        st.markdown("#### 🏆 Menu Terlaris")
        qty_map: dict = {}
        rev_map: dict = {}
        for t in st.session_state.riwayat:
            for n, d in t["items"].items():
                qty_map[n] = qty_map.get(n, 0) + d["qty"]
                rev_map[n] = rev_map.get(n, 0) + d["harga"] * d["qty"]

        df_pop = pd.DataFrame({
            "Menu": list(qty_map.keys()),
            "Qty Terjual": list(qty_map.values()),
            "Total Pendapatan": [fmt_rp(v) for v in rev_map.values()],
        }).sort_values("Qty Terjual", ascending=False).reset_index(drop=True)
        df_pop.index += 1
        st.dataframe(df_pop, use_container_width=True)

        # Chart sederhana
        if len(qty_map) > 1:
            st.markdown("#### 📊 Grafik Penjualan per Menu")
            chart_df = pd.DataFrame({
                "Menu": list(qty_map.keys()),
                "Qty": list(qty_map.values()),
            }).set_index("Menu")
            st.bar_chart(chart_df)

        # Export
        st.markdown("#### 📥 Ekspor Data")
        riwayat_flat = []
        for t in st.session_state.riwayat:
            for nama, d in t["items"].items():
                riwayat_flat.append({
                    "No Transaksi": t["no"],
                    "Waktu": t["waktu"],
                    "Pelanggan": t["pelanggan"],
                    "Meja": t["meja"],
                    "Menu": nama,
                    "Qty": d["qty"],
                    "Harga Satuan": d["harga"],
                    "Subtotal Item": d["harga"] * d["qty"],
                    "Total Transaksi": t["total"],
                })
        df_export = pd.DataFrame(riwayat_flat)
        csv = df_export.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download CSV",
            data=csv,
            file_name=f"laporan_kasir_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True,
        )