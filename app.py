import streamlit as st
from datetime import datetime
import random

# Konfigurasi Halaman
st.set_page_config(
    page_title="Kopi Nakula - Digital Menu",
    page_icon="☕",
    layout="centered"
)

# Styling CSS Kustom (Modern, Estetik & Responsif di HP)
st.markdown("""
    <style>
    @import url('https://googleapis.com');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 1.2rem;
        padding-right: 1.2rem;
    }
    .cafe-banner {
        background: linear-gradient(135deg, #4A3222 0%, #7C5841 100%);
        padding: 1.8rem 1.2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(74, 50, 34, 0.2);
    }
    .cafe-banner h1 {
        margin: 0;
        font-size: 1.8rem;
        letter-spacing: 0.5px;
    }
    .cafe-banner p {
        margin: 0.4rem 0 0 0;
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .menu-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #2C1E16;
        margin-bottom: 2px;
    }
    .menu-desc {
        font-size: 0.8rem;
        color: #6E6259;
        margin-bottom: 6px;
    }
    .menu-price {
        font-size: 0.95rem;
        font-weight: 700;
        color: #8B4513;
    }
    .stButton>button {
        background-color: #6F4E37;
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        width: 100%;
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #523826;
        color: white;
        transform: translateY(-1px);
    }
    .receipt-box {
        background-color: #FFFDF9;
        border: 2px dashed #C8B6A6;
        border-radius: 14px;
        padding: 1.5rem;
        color: #2C1E16;
        font-family: 'Courier New', Courier, monospace;
        margin-top: 1rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
    .receipt-header {
        text-align: center;
        border-bottom: 1px dashed #A4907C;
        padding-bottom: 10px;
        margin-bottom: 12px;
    }
    .receipt-footer {
        text-align: center;
        border-top: 1px dashed #A4907C;
        padding-top: 10px;
        margin-top: 12px;
        font-size: 0.85rem;
    }
    </style>
""", unsafe_allow_html=True)

# Header Kafe Modern
st.markdown("""
    <div class="cafe-banner">
        <h1>☕ Kopi Nakula</h1>
        <p>Specialty Coffee & Comfort Food • Digital Self-Order</p>
    </div>
""", unsafe_allow_html=True)

# Data Menu Lengkap dengan Foto & Deskripsi
menu_items = {
    "Palm Sugar Latte": {
        "harga": 25000,
        "desc": "Espresso house blend dengan susu segar & gula aren organik.",
        "img": "https://unsplash.com"
    },
    "Caramel Macchiato": {
        "harga": 32000,
        "desc": "Perpaduan espresso, steamed milk lembut, dan saus karamel.",
        "img": "https://unsplash.com"
    },
    "Americano Ice": {
        "harga": 20000,
        "desc": "Double shot espresso pilihan disajikan dingin menyegarkan.",
        "img": "https://unsplash.com"
    },
    "Croissant Butter": {
        "harga": 22000,
        "desc": "Pastry renyah berlapis mentega Prancis yang dipanggang hangat.",
        "img": "https://unsplash.com"
    },
    "French Fries": {
        "harga": 18000,
        "desc": "Kentang goreng renyah dengan taburan bumbu gurih & saus.",
        "img": "https://unsplash.com"
    }
}

# Inisialisasi State Aplikasi
if "cart" not in st.session_state:
    st.session_state.cart = {}
if "order_stage" not in st.session_state:
    st.session_state.order_stage = "ordering"
if "order_data" not in st.session_state:
    st.session_state.order_data = {}

def reset_order():
    st.session_state.cart = {}
    st.session_state.order_stage = "ordering"
    st.session_state.order_data = {}

# ==========================================
# HALAMAN 2: PEMBAYARAN QRIS
# ==========================================
if st.session_state.order_stage == "qris_wait":
    data = st.session_state.order_data
    st.subheader("📱 Pembayaran QRIS")
    st.info(f"Silakan scan kode QRIS di bawah ini sebesar **Rp {data['grand_total']:,}** untuk menyelesaikan pesanan.")
    
    qr_payload = f"KOPI-NAKULA-{data['order_id']}-RP{data['grand_total']}"
    qr_url = f"https://qrserver.com{qr_payload}"
    
    col_l, col_mid, col_r = st.columns([1, 2, 1])
    with col_mid:
        st.image(qr_url, caption=f"QRIS Kopi Nakula • ID: {data['order_id']}", use_container_width=True)
    
    st.markdown(f"""
        <div style='text-align: center; margin-bottom: 1rem;'>
            <span style='font-size: 0.9rem; color: #555;'>Total Tagihan:</span><br>
            <span style='font-size: 1.5rem; font-weight: bold; color: #6F4E37;'>Rp {data['grand_total']:,}</span>
        </div>
    """, unsafe_allow_html=True)
    
    col_batal, col_konfirm = st.columns(2)
    with col_batal:
        if st.button("⬅️ Ubah Pesanan"):
            st.session_state.order_stage = "ordering"
            st.rerun()
    with col_konfirm:
        if st.button("✅ Saya Sudah Bayar"):
            st.session_state.order_data["status"] = "LUNAS (QRIS)"
            st.session_state.order_data["waktu"] = datetime.now().strftime("%d/%m/%Y %H:%M")
            st.session_state.order_stage = "receipt"
            st.rerun()

# ==========================================
# HALAMAN 3: STRUK DIGITAL / RIWAYAT PEMBAYARAN
# ==========================================
elif st.session_state.order_stage == "receipt":
    data = st.session_state.order_data
    st.success("🎉 Pesanan berhasil diproses! Tunjukkan struk ini jika diperlukan.")
    
    items_html = ""
    for item, qty in data["items"].items():
        subtotal = menu_items[item]["harga"] * qty
        items_html += f"""
        <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
            <span>{item} x{qty}</span>
            <span>Rp {subtotal:,}</span>
        </div>
        """
    
    st.markdown(f"""
        <div class="receipt-box">
            <div class="receipt-header">
                <strong style="font-size: 1.2rem;">KOPI NAKULA</strong><br>
                <span>Struk & Riwayat Pembayaran</span>
            </div>
            <div style="font-size: 0.85rem; margin-bottom: 12px;">
                <div><strong>No. Order :</strong> #{data['order_id']}</div>
                <div><strong>Waktu     :</strong> {data['waktu']}</div>
                <div><strong>Pelanggan :</strong> {data['nama']}</div>
                <div><strong>Meja      :</strong> {data['meja']}</div>
                <div><strong>Metode    :</strong> {data['metode']}</div>
                <div><strong>Status    :</strong> {data['status']}</div>
            </div>
            <div style="border-top: 1px dashed #A4907C; border-bottom: 1px dashed #A4907C; padding: 10px 0; margin-bottom: 10px; font-size: 0.9rem;">
                {items_html}
            </div>
            <div style="font-size: 0.9rem;">
                <div style="display: flex; justify-content: space-between;">
                    <span>Subtotal</span>
                    <span>Rp {data['subtotal']:,}</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span>Pajak (10%)</span>
                    <span>Rp {data['pajak']:,}</span>
                </div>
                <div style="display: flex; justify-content: space-between; font-weight: bold; font-size: 1.05rem; margin-top: 6px;">
                    <span>TOTAL BAYAR</span>
                    <span>Rp {data['grand_total']:,}</span>
                </div>
            </div>
            <div class="receipt-footer">
                Terima kasih telah memesan di Kopi Nakula!<br>
                Pesanan Anda sedang disiapkan barista kami ☕
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    st.write("")
    if st.button("🛍️ Buat Pesanan Baru"):
        reset_order()
        st.rerun()

# ==========================================
# HALAMAN 1: MENU UTAMA & KERANJANG
# ==========================================
else:
    col_nama, col_meja = st.columns([2, 1])
    with col_nama:
        nama_pelanggan = st.text_input("👤 Nama Anda:", placeholder="Ketik nama Anda...")
    with col_meja:
        nomor_meja = st.selectbox("📍 Meja:", ["Meja 1", "Meja 2", "Meja 3", "Meja 4", "VIP 1"])

    st.divider()
    st.subheader("📋 Daftar Menu")

    for item, info in menu_items.items():
        with st.container():
            col_img, col_detail, col_btn = st.columns([1.2, 2.3, 1.1])
            with col_img:
                st.image(info["img"], use_container_width=True)
            with col_detail:
                st.markdown(f"<div class='menu-title'>{item}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='menu-desc'>{info['desc']}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='menu-price'>Rp {info['harga']:,}</div>", unsafe_allow_html=True)
            with col_btn:
                st.write("")
                qty_now = st.session_state.cart.get(item, 0)
                btn_label = f"+ Tambah ({qty_now})" if qty_now > 0 else "+ Tambah"
                if st.button(btn_label, key=f"add_{item}"):
                    st.session_state.cart[item] = qty_now + 1
                    st.toast(f"{item} ditambahkan!")
                    st.rerun()





st.markdown("", unsafe_allow_html=True)
st.subheader("🛒 Ringkasan Pesanan")
if st.session_state.cart:
total_belanja = 0
for item, qty in list(st.session_state.cart.items()):
harga_satuan = menu_items[item]["harga"]
subtotal = harga_satuan * qty
total_belanja += subtotal
c1, c2, c3 = st.columns([2.5, 1.5, 0.8])
c1.write(f"{item} (x{qty})")
c2.write(f"Rp {subtotal:,}")
if c3.button("➖", key=f"min_{item}", help="Kurangi 1"):
if st.session_state.cart[item] > 1:
st.session_state.cart[item] -= 1
else:
del st.session_state.cart[item]
st.rerun()
pajak = int(total_belanja * 0.1)
grand_total = total_belanja + pajak
st.markdown("---")
st.write(f"Subtotal: Rp {total_belanja:,}")
st.write(f"Pajak (10%): Rp {pajak:,}")
st.markdown(f"### Total Bayar: Rp {grand_total:,}")
st.markdown("#### 💳 Pilih Metode Pembayaran")
metode_bayar = st.radio(
"Metode Pembayaran:",
["QRIS (Scan Barcode)", "Tunai / Cash (Bayar di Kasir)"],
label_visibility="collapsed"
)
st.write("")
col_kirim, col_hapus = st.columns(2)
with col_kirim:
if st.button("✅ Kirim Pesanan"):
if not nama_pelanggan.strip():
st.error("⚠️ Harap isi Nama Anda terlebih dahulu!")
else:
order_id = f"NKL-{random.randint(1000, 9999)}"
st.session_state.order_data = {
"order_id": order_id,
"nama": nama_pelanggan.strip(),
"meja": nomor_meja,
"items": dict(st.session_state.cart),
"subtotal": total_belanja,
"pajak": pajak,
"grand_total": grand_total,
"metode": metode_bayar,
"waktu": datetime.now().strftime("%d/%m/%Y %H:%M")
}
if "QRIS" in metode_bayar:
st.session_state.order_stage = "qris_wait"
else:
st.session_state.order_data["status"] = "MENUNGGU PEMBAYARAN TUNAI DI KASIR"
st.session_state.order_stage = "receipt"
st.rerun()
with col_hapus:
if st.button("🗑️ Kosongkan"):
st.session_state.cart = {}
st.rerun()
else:
st.info("Keranjang masih kosong. Silakan pilih menu favoritmu di atas.")