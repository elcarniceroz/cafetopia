import streamlit as st
from datetime import datetime
import random
import io
from PIL import Image, ImageDraw
import qrcode

st.set_page_config(page_title="Kopi Nakula - Digital Menu", page_icon="☕", layout="centered")

st.markdown("""
<style>
.block-container { padding: 1.5rem 1.2rem 3rem 1.2rem; }
.cafe-banner { background: linear-gradient(135deg, #4A3222 0%, #7C5841 100%); padding: 1.8rem 1.2rem; border-radius: 16px; color: white; text-align: center; margin-bottom: 1.5rem; box-shadow: 0 4px 15px rgba(74,50,34,0.2); }
.cafe-banner h1 { margin: 0; font-size: 1.8rem; }
.cafe-banner p { margin: 0.4rem 0 0 0; font-size: 0.9rem; opacity: 0.9; }
.menu-title { font-size: 1.05rem; font-weight: 700; color: #2C1E16; margin-bottom: 2px; }
.menu-desc { font-size: 0.8rem; color: #6E6259; margin-bottom: 6px; }
.menu-price { font-size: 0.95rem; font-weight: 700; color: #8B4513; }
.stButton>button { background-color: #6F4E37; color: white; border-radius: 10px; border: none; font-weight: 600; width: 100%; padding: 0.5rem 1rem; }
.stButton>button:hover { background-color: #523826; color: white; }
.receipt-box { background-color: #FFFDF9; border: 2px dashed #C8B6A6; border-radius: 14px; padding: 1.5rem; color: #2C1E16; font-family: 'Courier New', monospace; margin-top: 1rem; }
.receipt-header { text-align: center; border-bottom: 1px dashed #A4907C; padding-bottom: 10px; margin-bottom: 12px; }
.receipt-footer { text-align: center; border-top: 1px dashed #A4907C; padding-top: 10px; margin-top: 12px; font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

# Fungsi pembuat gambar kartu menu estetik otomatis (anti gagal load)
def buat_ikon_menu(warna_bg, teks_ikon):
    img = Image.new("RGB", (200, 200), color=warna_bg)
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 190, 190], outline="#FFFFFF", width=4)
    d.text((65, 85), teks_ikon, fill="#FFFFFF")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

# Fungsi pembuat QRIS langsung dari Python
def buat_qris(teks):
    qr = qrcode.make(teks)
    buf = io.BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()

st.markdown('<div class="cafe-banner"><h1>☕ Kopi Nakula</h1><p>Specialty Coffee & Comfort Food • Digital Self-Order</p></div>', unsafe_allow_html=True)

menu_items = {
    "Palm Sugar Latte": {"harga": 25000, "desc": "Espresso house blend dengan susu segar & gula aren organik.", "warna": "#6F4E37", "kode": "LATTE"},
    "Caramel Macchiato": {"harga": 32000, "desc": "Perpaduan espresso, steamed milk lembut, dan saus karamel.", "warna": "#A0522D", "kode": "CARAMEL"},
    "Americano Ice": {"harga": 20000, "desc": "Double shot espresso pilihan disajikan dingin menyegarkan.", "warna": "#3E2723", "kode": "AMERICANO"},
    "Croissant Butter": {"harga": 22000, "desc": "Pastry renyah berlapis mentega Prancis yang dipanggang hangat.", "warna": "#C68B59", "kode": "PASTRY"},
    "French Fries": {"harga": 18000, "desc": "Kentang goreng renyah dengan taburan bumbu gurih & saus.", "warna": "#D4A373", "kode": "SNACK"}
}

for k, v in [("cart", {}), ("stage", "order"), ("odata", {})]:
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.stage == "qris":
    d = st.session_state.odata
    st.subheader("📱 Pembayaran QRIS")
    st.info(f"Scan kode QRIS di bawah ini sebesar **Rp {d['total']:,}** untuk menyelesaikan pesanan.")
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.image(buat_qris(f"QRIS-KOPINAKULA-{d['id']}-RP{d['total']}"), caption=f"QRIS Kopi Nakula • ID: {d['id']}", use_container_width=True)
    st.markdown(f"<div style='text-align:center; margin-bottom:1rem;'>Total Tagihan:<br><span style='font-size:1.5rem; font-weight:bold; color:#6F4E37;'>Rp {d['total']:,}</span></div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    if c1.button("⬅️ Ubah Pesanan"):
        st.session_state.stage = "order"
        st.rerun()
    if c2.button("✅ Saya Sudah Bayar"):
        st.session_state.odata["status"] = "LUNAS (QRIS)"
        st.session_state.odata["waktu"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        st.session_state.stage = "receipt"
        st.rerun()

elif st.session_state.stage == "receipt":
    d = st.session_state.odata
    st.success("🎉 Pesanan berhasil diproses! Tunjukkan struk ini ke kasir/barista.")
    rows = "".join([f"<div style='display:flex;justify-content:space-between;margin-bottom:4px;'><span>{k} x{q}</span><span>Rp {menu_items[k]['harga']*q:,}</span></div>" for k, q in d["items"].items()])
    st.markdown(f"""
    <div class="receipt-box">
        <div class="receipt-header"><strong style="font-size:1.2rem;">KOPI NAKULA</strong><br><span>Struk & Riwayat Pembayaran</span></div>
        <div style="font-size:0.85rem; margin-bottom:12px;">
            <div><strong>No. Order :</strong> #{d['id']}</div><div><strong>Waktu     :</strong> {d['waktu']}</div>
            <div><strong>Pelanggan :</strong> {d['nama']}</div><div><strong>Meja      :</strong> {d['meja']}</div>
            <div><strong>Metode    :</strong> {d['metode']}</div><div><strong>Status    :</strong> {d['status']}</div>
        </div>
        <div style="border-top:1px dashed #A4907C; border-bottom:1px dashed #A4907C; padding:10px 0; margin-bottom:10px; font-size:0.9rem;">{rows}</div>
        <div style="font-size:0.9rem;">
            <div style="display:flex;justify-content:space-between;"><span>Subtotal</span><span>Rp {d['sub']:,}</span></div>
            <div style="display:flex;justify-content:space-between;"><span>Pajak (10%)</span><span>Rp {d['tax']:,}</span></div>
            <div style="display:flex;justify-content:space-between;font-weight:bold;font-size:1.05rem;margin-top:6px;"><span>TOTAL BAYAR</span><span>Rp {d['total']:,}</span></div>
        </div>
        <div class="receipt-footer">Terima kasih telah memesan di Kopi Nakula!<br>Pesanan Anda sedang disiapkan barista kami ☕</div>
    </div>""", unsafe_allow_html=True)
    st.write("")
    if st.button("🛍️ Buat Pesanan Baru"):
        st.session_state.cart, st.session_state.stage, st.session_state.odata = {}, "order", {}
        st.rerun()

else:
    c_nama, c_meja = st.columns([2, 1])
    nama = c_nama.text_input("👤 Nama Anda:", placeholder="Ketik nama Anda...")
    meja = c_meja.selectbox("📍 Meja:", ["Meja 1", "Meja 2", "Meja 3", "Meja 4", "VIP 1"])
    st.divider()
    st.subheader("📋 Daftar Menu")
    for item, info in menu_items.items():
        c1, c2, c3 = st.columns([1.1, 2.4, 1.1])
        c1.image(buat_ikon_menu(info["warna"], info["kode"]), use_container_width=True)
        c2.markdown(f"<div class='menu-title'>{item}</div><div class='menu-desc'>{info['desc']}</div><div class='menu-price'>Rp {info['harga']:,}</div>", unsafe_allow_html=True)
        c3.write("")
        q = st.session_state.cart.get(item, 0)
        if c3.button(f"+ Tambah ({q})" if q > 0 else "+ Tambah", key=f"add_{item}"):
            st.session_state.cart[item] = q + 1
            st.toast(f"{item} ditambahkan!")
            st.rerun()
        st.markdown("<hr style='margin:0.6rem 0; border-color:#EFE6DD;'>", unsafe_allow_html=True)

    st.subheader("🛒 Ringkasan Pesanan")
    if st.session_state.cart:
        sub = 0
        for item, qty in list(st.session_state.cart.items()):
            hrg = menu_items[item]["harga"] * qty
            sub += hrg
            r1, r2, r3 = st.columns([2.5, 1.5, 0.8])
            r1.write(f"**{item}** (x{qty})")
            r2.write(f"Rp {hrg:,}")
            if r3.button("➖", key=f"min_{item}"):
                if st.session_state.cart[item] > 1: st.session_state.cart[item] -= 1
                else: del st.session_state.cart[item]
                st.rerun()
        tax = int(sub * 0.1)
        tot = sub + tax
        st.markdown("---")
        st.write(f"Subtotal: **Rp {sub:,}** | Pajak (10%): **Rp {tax:,}**")
        st.markdown(f"### Total Bayar: Rp {tot:,}")
        metode = st.radio("💳 Metode Pembayaran:", ["QRIS (Scan Barcode)", "Tunai / Cash (Bayar di Kasir)"])
        b1, b2 = st.columns(2)
        if b1.button("✅ Kirim Pesanan"):
            if not nama.strip():
                st.error("⚠️ Harap isi Nama Anda terlebih dahulu!")
            else:
                st.session_state.odata = {"id": f"NKL-{random.randint(1000,9999)}", "nama": nama.strip(), "meja": meja, "items": dict(st.session_state.cart), "sub": sub, "tax": tax, "total": tot, "metode": metode, "waktu": datetime.now().strftime("%d/%m/%Y %H:%M"), "status": "MENUNGGU PEMBAYARAN TUNAI DI KASIR"}
                st.session_state.stage = "qris" if "QRIS" in metode else "receipt"
                st.rerun()
        if b2.button("🗑️ Kosongkan"):
            st.session_state.cart = {}
            st.rerun()
    else:
        st.info("Keranjang masih kosong. Silakan pilih menu favoritmu di atas.")
