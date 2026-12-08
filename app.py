import streamlit as st
from datetime import datetime
import random, io, base64, qrcode, urllib.request, urllib.parse, json
from PIL import Image, ImageDraw
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer
from qrcode.image.styles.colormasks import SolidFillColorMask

st.set_page_config(page_title="Kopi Nakula", page_icon="☕", layout="centered")

st.markdown("""
<style>
@import url('https://googleapis.com');

/* Paksa Tema Terang Bersih & Font Modern */
html, body, [data-testid="stAppViewContainer"], .main {
    background-color: #F6F3EE !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #1F1712 !important;
}
.block-container {
    max-width: 440px !important;
    padding: 0.8rem 0.9rem 4rem 0.9rem !important;
    margin: auto;
}
header[data-testid="stHeader"], footer { display: none !important; }

/* Header Hero Modern */
.hero-card {
    background: linear-gradient(145deg, #2C1A12 0%, #5C3A28 65%, #82553C 100%) !important;
    padding: 1.5rem 1.2rem;
    border-radius: 22px;
    color: #FFFFFF !important;
    margin-bottom: 1.1rem;
    box-shadow: 0 10px 25px rgba(44, 26, 18, 0.22);
    position: relative;
}
.hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    color: #F5E6D3 !important;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 20px;
    letter-spacing: 0.8px;
    margin-bottom: 8px;
}
.hero-card h1 { color: #FFFFFF !important; font-size: 1.6rem !important; font-weight: 800; margin: 0; letter-spacing: -0.5px; }
.hero-card p { color: #EADBC8 !important; font-size: 0.82rem; margin: 4px 0 0 0; }

/* Input Box Rapi */
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border-radius: 14px !important;
    border: 1.5px solid #E5DDD3 !important;
    color: #1F1712 !important;
}
label, .stMarkdown p { color: #2C1E16 !important; }

/* Kartu Menu Modern */
.menu-item-box {
    background: #FFFFFF !important;
    border-radius: 18px;
    padding: 12px;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 14px;
    box-shadow: 0 4px 14px rgba(31, 23, 18, 0.05);
    border: 1px solid #EFEAE2;
}
.menu-thumb {
    width: 82px;
    height: 82px;
    border-radius: 14px;
    object-fit: cover;
    flex-shrink: 0;
}
.m-cat { font-size: 0.68rem; font-weight: 700; color: #9C6644 !important; text-transform: uppercase; letter-spacing: 0.6px; }
.m-name { font-size: 1rem; font-weight: 800; color: #1F1712 !important; margin: 1px 0 3px 0; }
.m-desc { font-size: 0.75rem; color: #6E6259 !important; line-height: 1.3; margin-bottom: 6px; }
.m-price { font-size: 0.94rem; font-weight: 800; color: #5C3A28 !important; }

/* Semua Tombol Streamlit Modern */
.stButton > button {
    background: linear-gradient(135deg, #4A3222, #6F4E37) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.65rem 1rem !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    box-shadow: 0 4px 12px rgba(74, 50, 34, 0.18) !important;
    width: 100%;
    margin-bottom: 10px;
}
.stButton > button:active { transform: scale(0.98); }

/* Kartu Pembayaran Besar & Kontras */
.pay-box-on {
    background: linear-gradient(135deg, #2C1A12, #4A3222) !important;
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 6px 16px rgba(44, 26, 18, 0.25);
}
.pay-box-off {
    background: #FFFFFF !important;
    border: 2px solid #E2D9CE !important;
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.pay-left { display: flex; align-items: center; gap: 12px; }
.pay-icon { font-size: 1.6rem; }
.pay-title-on { color: #FFFFFF !important; font-size: 1.05rem; font-weight: 800; }
.pay-sub-on { color: #E6CCB2 !important; font-size: 0.78rem; }
.pay-title-off { color: #1F1712 !important; font-size: 1.05rem; font-weight: 800; }
.pay-sub-off { color: #6E6259 !important; font-size: 0.78rem; }
.pay-badge-on { background: #D4A373; color: #1F1712 !important; font-size: 0.72rem; font-weight: 800; padding: 4px 10px; border-radius: 20px; }

/* Struk Modern */
.receipt-card {
    background: #FFFFFF !important;
    border-radius: 20px;
    padding: 1.4rem;
    box-shadow: 0 8px 24px rgba(0,0,0,0.07);
    border-top: 6px solid #4A3222;
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.receipt-card * { color: #1F1712 !important; }
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def ambil_foto_wiki(judul, warna_bg):
    try:
        q = urllib.parse.quote(judul)
        host = "en.wikipedia." + "org"
        api = f"https://{host}/w/api.php?action=query&titles={q}&prop=pageimages&format=json&pithumbsize=300"
        req = urllib.request.Request(api, headers={"User-Agent": "KopiNakulaBot/1.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=6).read().decode())
        pages = data["query"]["pages"]
        img_url = list(pages.values())[0]["thumbnail"]["source"]
        img_req = urllib.request.Request(img_url, headers={"User-Agent": "KopiNakulaBot/1.0"})
        img = Image.open(urllib.request.urlopen(img_req, timeout=6)).convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        img = Image.new("RGB", (140, 140), warna_bg)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((42, 45, 98, 105), radius=12, fill="#FFFFFF")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

def buat_qris_estetik(order_id, total_rp):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=1)
    qr.add_data(f"QRIS-KOPINAKULA-{order_id}-RP{total_rp}")
    qr.make(fit=True)
    qr_img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        color_mask=SolidFillColorMask(back_color=(255, 253, 249), front_color=(44, 26, 18))
    ).convert("RGB").resize((250, 250))

    card = Image.new("RGB", (340, 430), "#F6F3EE")
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((12, 12, 328, 418), radius=24, fill="#FFFFFF", outline="#DFD3C3", width=3)
    d.rounded_rectangle((24, 24, 316, 84), radius=16, fill="#2C1A12")
    d.text((170, 44), "QRIS PAYMENT", fill="#FFFFFF", anchor="mm", font_size=18)
    d.text((170, 66), "KOPI NAKULA • OFFICIAL", fill="#E6CCB2", anchor="mm", font_size=11)
    card.paste(qr_img, (45, 102))
    d.text((170, 372), f"ORDER #{order_id}", fill="#6E6259", anchor="mm", font_size=13)
    d.text((170, 394), f"Rp {total_rp:,}", fill="#5C3A28", anchor="mm", font_size=21)
    buf = io.BytesIO()
    card.save(buf, format="PNG")
    return buf.getvalue()
st.markdown("""
<div class="hero-card">
    <div class="hero-badge">✨ DIGITAL SELF-ORDER</div>
    <h1>☕ Kopi Nakula</h1>
    <p>Specialty Coffee & Comfort Food • Pesan langsung dari mejamu</p>
</div>
""", unsafe_allow_html=True)

menu_items = {
    "Palm Sugar Latte": {"cat": "Signature Coffee", "harga": 25000, "desc": "Espresso house blend, susu segar & gula aren organik.", "img": ambil_foto_wiki("Latte", "#6F4E37")},
    "Caramel Macchiato": {"cat": "Artisan Coffee", "harga": 32000, "desc": "Espresso, steamed milk lembut & saus karamel.", "img": ambil_foto_wiki("Latte macchiato", "#8D5B4C")},
    "Americano Ice": {"cat": "Classic Black", "harga": 20000, "desc": "Double shot espresso dingin yang menyegarkan.", "img": ambil_foto_wiki("Iced coffee", "#3E2723")},
    "Croissant Butter": {"cat": "Fresh Pastry", "harga": 22000, "desc": "Pastry renyah berlapis mentega Prancis hangat.", "img": ambil_foto_wiki("Croissant", "#B07D62")},
    "French Fries": {"cat": "Light Bites", "harga": 18000, "desc": "Kentang goreng renyah gurih dengan saus spesial.", "img": ambil_foto_wiki("French fries", "#9C6644")}
}

for k, v in (("cart", {}), ("stage", "order"), ("odata", {}), ("pay_choice", "QRIS")):
    if k not in st.session_state: st.session_state[k] = v

if st.session_state.stage == "qris":
    d = st.session_state.odata
    st.markdown("### 📱 Pembayaran QRIS")
    st.info("Scan kartu QRIS di bawah menggunakan aplikasi m-Banking atau e-Wallet (GoPay, OVO, DANA, ShopeePay).")
    _, mid, _ = st.columns((1, 4, 1))
    with mid:
        st.image(buat_qris_estetik(d['id'], d['total']), use_container_width=True)
    st.write("")
    if st.button("✅ Konfirmasi Saya Sudah Bayar"):
        st.session_state.odata["status"] = "LUNAS • QRIS"
        st.session_state.odata["waktu"] = datetime.now().strftime("%d %b %Y, %H:%M")
        st.session_state.stage = "receipt"; st.rerun()
    if st.button("⬅️ Kembali Ubah Pesanan"):
        st.session_state.stage = "order"; st.rerun()

elif st.session_state.stage == "receipt":
    d = st.session_state.odata
    st.success("🎉 Pesanan berhasil dikirim ke barista! Simpan struk ini ya.")
    rows = "".join((f"<div style='display:flex;justify-content:space-between;margin-bottom:6px;font-size:0.88rem;'><span><strong>{k}</strong> ×{q}</span><span>Rp {menu_items[k]['harga']*q:,}</span></div>" for k, q in d["items"].items()))
    st.markdown(f"""
    <div class="receipt-card">
        <div style="text-align:center;border-bottom:1.5px dashed #DFD3C3;padding-bottom:12px;margin-bottom:12px;">
            <div style="font-size:1.2rem;font-weight:800;letter-spacing:-0.3px;">☕ KOPI NAKULA</div>
            <div style="font-size:0.78rem;color:#6E6259 !important;">Digital Receipt & Payment History</div>
        </div>
        <div style="font-size:0.82rem;margin-bottom:12px;line-height:1.6;">
            <div style="display:flex;justify-content:space-between;"><span>No. Order</span><strong>#{d['id']}</strong></div>
            <div style="display:flex;justify-content:space-between;"><span>Waktu</span><span>{d['waktu']}</span></div>
            <div style="display:flex;justify-content:space-between;"><span>Pemesan</span><strong>{d['nama']} ({d['meja']})</strong></div>
            <div style="display:flex;justify-content:space-between;"><span>Pembayaran</span><strong>{d['metode']}</strong></div>
            <div style="display:flex;justify-content:space-between;"><span>Status</span><strong style="color:#2E7D32 !important;">{d['status']}</strong></div>
        </div>
        <div style="border-top:1.5px dashed #DFD3C3;border-bottom:1.5px dashed #DFD3C3;padding:10px 0;margin-bottom:10px;">{rows}</div>
        <div style="font-size:0.85rem;line-height:1.6;">
            <div style="display:flex;justify-content:space-between;"><span>Subtotal</span><span>Rp {d['sub']:,}</span></div>
            <div style="display:flex;justify-content:space-between;"><span>Pajak Resto (10%)</span><span>Rp {d['tax']:,}</span></div>
            <div style="display:flex;justify-content:space-between;font-weight:800;font-size:1.1rem;margin-top:6px;padding-top:6px;border-top:1px solid #EFEAE2;"><span>TOTAL BAYAR</span><span>Rp {d['total']:,}</span></div>
        </div>
        <div style="text-align:center;margin-top:14px;font-size:0.78rem;color:#6E6259 !important;">Terima kasih telah memesan di Kopi Nakula ✨</div>
    </div>""", unsafe_allow_html=True)
    st.write("")
    if st.button("🛍️ Buat Pesanan Baru"):
        st.session_state.cart, st.session_state.stage, st.session_state.odata = {}, "order", {}; st.rerun()

else:
    nama = st.text_input("👤 Nama Pemesan", placeholder="Contoh: Budi")
    meja = st.selectbox("📍 Lokasi Meja", ("Meja 1", "Meja 2", "Meja 3", "Meja 4", "VIP 1"))

    st.markdown("### 📋 Pilih Menu")
    for item, info in menu_items.items():
        st.markdown(f"""
        <div class="menu-item-box">
            <img src="{info['img']}" class="menu-thumb">
            <div>
                <div class="m-cat">{info['cat']}</div>
                <div class="m-name">{item}</div>
                <div class="m-desc">{info['desc']}</div>
                <div class="m-price">Rp {info['harga']:,}</div>
            </div>
        </div>""", unsafe_allow_html=True)
        q = st.session_state.cart.get(item, 0)
        label_btn = f"🛒 Di Keranjang ({q} item)  •  + Tambah Lagi" if q > 0 else "➕ Tambah ke Pesanan"
        if st.button(label_btn, key=f"add_{item}"):
            st.session_state.cart[item] = q + 1; st.toast(f"{item} ditambahkan!"); st.rerun()

    st.markdown("---")
    st.markdown("### 🧾 Ringkasan & Pembayaran")
    if st.session_state.cart:
        sub = 0
        for item, qty in list(st.session_state.cart.items()):
            hrg = menu_items[item]["harga"] * qty; sub += hrg
            r1, r2 = st.columns((3.5, 1))
            r1.markdown(f"**{item}** ×{qty}  \nRp {hrg:,}")
            if r2.button("➖", key=f"min_{item}"):
                if st.session_state.cart[item] > 1: st.session_state.cart[item] -= 1
                else: del st.session_state.cart[item]
                st.rerun()

        tax = int(sub * 0.1); tot = sub + tax
        st.markdown(f"""
        <div style="background:#FFFFFF;padding:14px;border-radius:16px;border:1px solid #E5DDD3;margin:10px 0;">
            <div style="display:flex;justify-content:space-between;font-size:0.88rem;margin-bottom:4px;"><span>Subtotal</span><span>Rp {sub:,}</span></div>
            <div style="display:flex;justify-content:space-between;font-size:0.88rem;margin-bottom:8px;"><span>Pajak (10%)</span><span>Rp {tax:,}</span></div>
            <div style="display:flex;justify-content:space-between;font-size:1.15rem;font-weight:800;border-top:1px dashed #DFD3C3;padding-top:8px;"><span>Total Bayar</span><span>Rp {tot:,}</span></div>
        </div>""", unsafe_allow_html=True)

        st.markdown("#### 💳 Metode Pembayaran")
        is_qris = st.session_state.pay_choice == "QRIS"

        # Kartu Pilihan 1: QRIS (Full Width & Jelas Terbaca di HP)
        if is_qris:
            st.markdown('<div class="pay-box-on"><div class="pay-left"><span class="pay-icon">📱</span><div><div class="pay-title-on">QRIS (Scan Barcode)</div><div class="pay-sub-on">GoPay, OVO, DANA, ShopeePay, m-Banking</div></div></div><span class="pay-badge-on">✓ DIPILIH</span></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="pay-box-off"><div class="pay-left"><span class="pay-icon">📱</span><div><div class="pay-title-off">QRIS (Scan Barcode)</div><div class="pay-sub-off">GoPay, OVO, DANA, ShopeePay, m-Banking</div></div></div></div>', unsafe_allow_html=True)
            if st.button("Gunakan QRIS", key="btn_qris"):
                st.session_state.pay_choice = "QRIS"; st.rerun()

        # Kartu Pilihan 2: TUNAI (Full Width & Jelas Terbaca di HP)
        if not is_qris:
            st.markdown('<div class="pay-box-on"><div class="pay-left"><span class="pay-icon">💵</span><div><div class="pay-title-on">Tunai / Cash</div><div class="pay-sub-on">Bayar langsung di meja kasir</div></div></div><span class="pay-badge-on">✓ DIPILIH</span></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="pay-box-off"><div class="pay-left"><span class="pay-icon">💵</span><div><div class="pay-title-off">Tunai / Cash</div><div class="pay-sub-off">Bayar langsung di meja kasir</div></div></div></div>', unsafe_allow_html=True)
            if st.button("Gunakan Tunai / Cash", key="btn_tunai"):
                st.session_state.pay_choice = "TUNAI"; st.rerun()

        st.write("")
        if st.button("🚀 Kirim Pesanan Sekarang"):
            if not nama.strip(): st.error("⚠️ Harap isi Nama Pemesan dulu ya!")
            else:
                metode_label = "QRIS (Digital)" if is_qris else "Tunai / Cash"
                st.session_state.odata = {"id": f"NKL-{random.randint(1000,9999)}", "nama": nama.strip(), "meja": meja, "items": dict(st.session_state.cart), "sub": sub, "tax": tax, "total": tot, "metode": metode_label, "waktu": datetime.now().strftime("%d %b %Y, %H:%M"), "status": "MENUNGGU PEMBAYARAN DI KASIR"}
                st.session_state.stage = "qris" if is_qris else "receipt"; st.rerun()

        if st.button("🗑️ Kosongkan Keranjang"):
            st.session_state.cart = {}; st.rerun()
    else:
        st.info("Keranjang masih kosong. Yuk pilih menu favoritmu di atas!")
