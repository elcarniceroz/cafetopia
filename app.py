import streamlit as st
from datetime import datetime
import random
import io
import qrcode

st.set_page_config(page_title="Kopi Nakula - Digital Menu", page_icon="☕", layout="centered")

# CSS Khusus Tampilan Mobile App yang Kompak & Estetik
st.markdown("""
<style>
@import url('https://googleapis.com');
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
.block-container { max-width: 480px !important; padding: 1rem 0.9rem 3rem 0.9rem !important; margin: auto; }
header[data-testid="stHeader"] { display: none; }

/* Banner Atas Kompak */
.cafe-banner { background: linear-gradient(135deg, #3E2723 0%, #6F4E37 100%); padding: 1.2rem 1rem; border-radius: 16px; color: white; text-align: center; margin-bottom: 1rem; box-shadow: 0 4px 12px rgba(62,39,35,0.18); }
.cafe-banner h1 { margin: 0; font-size: 1.45rem !important; font-weight: 700; }
.cafe-banner p { margin: 0.25rem 0 0 0; font-size: 0.8rem; opacity: 0.9; }

/* Kartu Menu Rapi di HP */
.menu-card { display: flex; align-items: center; background: #FFFFFF; border: 1px solid #EFE6DD; border-radius: 14px; padding: 10px; margin-bottom: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.03); gap: 12px; }
.menu-img { width: 78px; height: 78px; border-radius: 12px; object-fit: cover; flex-shrink: 0; }
.menu-info { flex-grow: 1; }
.menu-title { font-size: 0.95rem; font-weight: 700; color: #2C1E16; margin-bottom: 2px; line-height: 1.2; }
.menu-desc { font-size: 0.74rem; color: #7A6F66; margin-bottom: 5px; line-height: 1.25; }
.menu-price { font-size: 0.88rem; font-weight: 700; color: #8B4513; }

/* Tombol Estetik */
.stButton>button { background-color: #6F4E37; color: white; border-radius: 10px; border: none; font-weight: 600; font-size: 0.85rem; padding: 0.45rem 0.8rem; width: 100%; }
.stButton>button:hover { background-color: #4A3222; color: white; }

/* Struk Digital */
.receipt-box { background-color: #FFFDF9; border: 1.5px dashed #C8B6A6; border-radius: 14px; padding: 1.2rem; color: #2C1E16; font-family: 'Courier New', monospace; margin-top: 0.8rem; }
.receipt-header { text-align: center; border-bottom: 1px dashed #A4907C; padding-bottom: 8px; margin-bottom: 10px; }
.receipt-footer { text-align: center; border-top: 1px dashed #A4907C; padding-top: 8px; margin-top: 10px; font-size: 0.8rem; }
</style>
""", unsafe_allow_html=True)

def buat_qris(teks):
    qr = qrcode.make(teks)
    buf = io.BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()

st.markdown('<div class="cafe-banner"><h1>☕ Kopi Nakula</h1><p>Specialty Coffee & Comfort Food</p></div>', unsafe_allow_html=True)

# Foto Menu Asli (Pexels CDN - Cepat & Stabil di HP)
menu_items = {
    "Palm Sugar Latte": {
        "harga": 25000,
        "desc": "Espresso house blend, susu segar & gula aren organik.",
        "img": "https://pexels.com"
    },
    "Caramel Macchiato": {
        "harga": 32000,
        "desc": "Espresso, steamed milk lembut, dan saus karamel.",
        "img": "https://pexels.com"
    },
    "Americano Ice": {
        "harga": 20000,
        "desc": "Double shot espresso dingin yang menyegarkan.",
        "img": "https://pexels.com"
    },
    "Croissant Butter": {
        "harga": 22000,
        "desc": "Pastry renyah berlapis mentega Prancis hangat.",
        "img": "https://pexels.com"
    },
    "French Fries": {
        "harga": 18000,
        "desc": "Kentang goreng renyah gurih dengan saus spesial.",
        "img": "https://pexels.com"
    }
}

for k, v in [("cart", {}), ("stage", "order"), ("odata", {})]:
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.stage == "qris":
    d = st.session_state.odata
    st.subheader("📱 Pembayaran QRIS")
    st.info(f"Scan kode QRIS di bawah sebesar **Rp {d['total']:,}**")
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.image(buat_qris(f"QRIS-KOPINAKULA-{d['id']}-RP{d['total']}"), use_container_width=True)
    st.markdown(f"<div style='text-align:center; margin-bottom:0.8rem;'>Total Tagihan:<br><span style='font-size:1.35rem; font-weight:bold; color:#6F4E37;'>Rp {d['total']:,}</span></div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    if c1.button("⬅️ Ubah"):
        st.session_state.stage = "order"
        st.rerun()
    if c2.button("✅ Sudah Bayar"):
        st.session_state.odata["status"] = "LUNAS (QRIS)"
        st.session_state.odata["waktu"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        st.session_state.stage = "receipt"
        st.rerun()

elif st.session_state.stage == "receipt":
    d = st.session_state.odata
    st.success("🎉 Pesanan diproses! Tunjukkan struk ini ke kasir/barista.")
    rows = "".join([f"<div style='display:flex;justify-content:space-between;margin-bottom:4px;'><span>{k} x{q}</span><span>Rp {menu_items[k]['harga']*q:,}</span></div>" for k, q in d["items"].items()])
    st.markdown(f"""
    <div class="receipt-box">
        <div class="receipt-header"><strong style="font-size:1.1rem;">KOPI NAKULA</strong><br><span>Struk & Riwayat Pembayaran</span></div>
        <div style="font-size:0.8rem; margin-bottom:10px;">
            <div><strong>No. Order :</strong> #{d['id']}</div><div><strong>Waktu     :</strong> {d['waktu']}</div>
            <div><strong>Pelanggan :</strong> {d['nama']}</div><div><strong>Meja      :</strong> {d['meja']}</div>
            <div><strong>Metode    :</strong> {d['metode']}</div><div><strong>Status    :</strong> {d['status']}</div>
        </div>
        <div style="border-top:1px dashed #A4907C; border-bottom:1px dashed #A4907C; padding:8px 0; margin-bottom:8px; font-size:0.85rem;">{rows}</div>
        <div style="font-size:0.85rem;">
            <div style="display:flex;justify-content:space-between;"><span>Subtotal</span><span>Rp {d['sub']:,}</span></div>
            <div style="display:flex;justify-content:space-between;"><span>Pajak (10%)</span><span>Rp {d['tax']:,}</span></div>
            <div style="display:flex;justify-content:space-between;font-weight:bold;font-size:1rem;margin-top:5px;"><span>TOTAL BAYAR</span><span>Rp {d['total']:,}</span></div>
        </div>
        <div class="receipt-footer">Terima kasih telah memesan di Kopi Nakula ☕</div>
    </div>""", unsafe_allow_html=True)
    st.write("")
    if st.button("🛍️ Buat Pesanan Baru"):
        st.session_state.cart, st.session_state.stage, st.session_state.odata = {}, "order", {}
        st.rerun()

else:
    nama = st.text_input("👤 Nama Pemesan:", placeholder="Ketik nama Anda...")
    meja = st.selectbox("📍 Pilih Meja:", ["Meja 1", "Meja 2", "Meja 3", "Meja 4", "VIP 1"])
    st.markdown("##### 📋 Daftar Menu")

    for item, info in menu_items.items():
        # Kartu HTML Kompak (Foto Kiri + Teks Kanan, anti membesar di HP)
        st.markdown(f"""
        <div class="menu-card">
            <img src="{info['img']}" class="menu-img">
            <div class="menu-info">
                <div class="menu-title">{item}</div>
                <div class="menu-desc">{info['desc']}</div>
                <div class="menu-price">Rp {info['harga']:,}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        q = st.session_state.cart.get(item, 0)
        if st.button(f"➕ Tambah ke Keranjang ({q})" if q > 0 else "➕ Tambah ke Keranjang", key=f"add_{item}"):
            st.session_state.cart[item] = q + 1
            st.toast(f"{item} ditambahkan!")
            st.rerun()

    st.divider()
    st.markdown("##### 🛒 Ringkasan Pesanan")
    if st.session_state.cart:
        sub = 0
        for item, qty in list(st.session_state.cart.items()):
            hrg = menu_items[item]["harga"] * qty
            sub += hrg
            r1, r2 = st.columns([3, 1])
            r1.write(f"**{item}** (x{qty}) — Rp {hrg:,}")
            if r2.button("➖", key=f"min_{item}"):
                if st.session_state.cart[item] > 1: st.session_state.cart[item] -= 1
                else: del st.session_state.cart[item]
                st.rerun()
        tax = int(sub * 0.1)
        tot = sub + tax
        st.write(f"Subtotal: **Rp {sub:,}** | Pajak (10%): **Rp {tax:,}**")
        st.markdown(f"#### Total Bayar: Rp {tot:,}")
        metode = st.radio("💳 Metode Pembayaran:", ["QRIS (Scan Barcode)", "Tunai / Cash (Bayar di Kasir)"])
        b1, b2 = st.columns(2)
        if b1.button("✅ Kirim Pesanan"):
            if not nama.strip():
                st.error("⚠️ Harap isi Nama Pemesan!")
            else:
                st.session_state.odata = {"id": f"NKL-{random.randint(1000,9999)}", "nama": nama.strip(), "meja": meja, "items": dict(st.session_state.cart), "sub": sub, "tax": tax, "total": tot, "metode": metode, "waktu": datetime.now().strftime("%d/%m/%Y %H:%M"), "status": "MENUNGGU PEMBAYARAN TUNAI DI KASIR"}
                st.session_state.stage = "qris" if "QRIS" in metode else "receipt"
                st.rerun()
        if b2.button("🗑️ Hapus"):
            st.session_state.cart = {}
            st.rerun()
    else:
        st.info("Keranjang masih kosong. Pilih menu di atas.")
