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
.block-container { max-width: 460px !important; padding: 1rem 0.9rem 3rem 0.9rem !important; margin: auto; }
header[data-testid="stHeader"] { display: none; }
.cafe-banner { background: linear-gradient(135deg, #3E2723, #6F4E37) !important; padding: 1.2rem; border-radius: 16px; text-align: center; margin-bottom: 1rem; }
.cafe-banner h1 { color: #FFFFFF !important; margin: 0; font-size: 1.45rem !important; }
.cafe-banner p { color: #F5EBE0 !important; margin: 4px 0 0 0; font-size: 0.82rem; }
.menu-card { display: flex; align-items: center; background-color: #FAF6F0 !important; border: 1px solid #DFD3C3 !important; border-radius: 14px; padding: 10px; margin-bottom: 8px; gap: 12px; }
.menu-img { width: 78px; height: 78px; border-radius: 12px; object-fit: cover; flex-shrink: 0; }
.menu-title { font-size: 0.96rem; font-weight: 700; color: #2C1E16 !important; margin-bottom: 2px; }
.menu-desc { font-size: 0.74rem; color: #5C4D43 !important; margin-bottom: 4px; line-height: 1.25; }
.menu-price { font-size: 0.88rem; font-weight: 700; color: #8B4513 !important; }
.stButton>button { background-color: #6F4E37 !important; color: #FFFFFF !important; border-radius: 12px; border: none; font-weight: 700; width: 100%; padding: 0.65rem 1rem !important; font-size: 0.95rem !important; }
.pay-card-active { background-color: #4A3222 !important; border: 2.5px solid #4A3222 !important; border-radius: 14px; padding: 14px 10px; text-align: center; margin-bottom: 6px; box-shadow: 0 4px 10px rgba(74,50,34,0.25); }
.pay-card-active .p-title { color: #FFFFFF !important; font-weight: 800; font-size: 1.05rem; margin-bottom: 2px; }
.pay-card-active .p-sub { color: #F5EBE0 !important; font-size: 0.78rem; }
.pay-card-idle { background-color: #FAF6F0 !important; border: 2px solid #D5BDAF !important; border-radius: 14px; padding: 14px 10px; text-align: center; margin-bottom: 6px; }
.pay-card-idle .p-title { color: #2C1E16 !important; font-weight: 800; font-size: 1.05rem; margin-bottom: 2px; }
.pay-card-idle .p-sub { color: #6E6259 !important; font-size: 0.78rem; }
.receipt-box { background-color: #FFFDF9 !important; border: 1.5px dashed #A4907C !important; border-radius: 14px; padding: 1.2rem; color: #2C1E16 !important; font-family: monospace; margin-top: 0.8rem; }
.receipt-box * { color: #2C1E16 !important; }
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
        color_mask=SolidFillColorMask(back_color=(255, 253, 249), front_color=(62, 39, 35))
    ).convert("RGB").resize((250, 250))

    card = Image.new("RGB", (340, 430), "#FAF6F0")
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((12, 12, 328, 418), radius=24, fill="#FFFDF9", outline="#D5BDAF", width=3)
    d.rounded_rectangle((24, 24, 316, 84), radius=16, fill="#4A3222")
    d.text((170, 44), "QRIS PAYMENT", fill="#FFFFFF", anchor="mm", font_size=18)
    d.text((170, 66), "KOPI NAKULA • OFFICIAL", fill="#E6CCB2", anchor="mm", font_size=11)
    card.paste(qr_img, (45, 102))
    d.text((170, 372), f"ORDER #{order_id}", fill="#6E6259", anchor="mm", font_size=13)
    d.text((170, 394), f"Rp {total_rp:,}", fill="#8B4513", anchor="mm", font_size=20)
    buf = io.BytesIO()
    card.save(buf, format="PNG")
    return buf.getvalue()
st.markdown('<div class="cafe-banner"><h1>☕ Kopi Nakula</h1><p>Specialty Coffee & Comfort Food</p></div>', unsafe_allow_html=True)

menu_items = {
    "Palm Sugar Latte": {"harga": 25000, "desc": "Espresso house blend, susu segar & gula aren organik.", "img": ambil_foto_wiki("Latte", "#6F4E37")},
    "Caramel Macchiato": {"harga": 32000, "desc": "Espresso, steamed milk lembut & saus karamel.", "img": ambil_foto_wiki("Latte macchiato", "#8D5B4C")},
    "Americano Ice": {"harga": 20000, "desc": "Double shot espresso dingin yang menyegarkan.", "img": ambil_foto_wiki("Iced coffee", "#3E2723")},
    "Croissant Butter": {"harga": 22000, "desc": "Pastry renyah berlapis mentega Prancis hangat.", "img": ambil_foto_wiki("Croissant", "#B07D62")},
    "French Fries": {"harga": 18000, "desc": "Kentang goreng renyah gurih dengan saus.", "img": ambil_foto_wiki("French fries", "#9C6644")}
}

for k, v in (("cart", {}), ("stage", "order"), ("odata", {}), ("pay_choice", "QRIS")):
    if k not in st.session_state: st.session_state[k] = v

if st.session_state.stage == "qris":
    d = st.session_state.odata
    st.subheader("📱 Pembayaran QRIS")
    st.info("Scan kartu QRIS di bawah menggunakan m-Banking atau e-Wallet Anda.")
    _, mid, _ = st.columns((1, 3, 1))
    with mid:
        st.image(buat_qris_estetik(d['id'], d['total']), use_container_width=True)
    st.write("")
    c1, c2 = st.columns(2)
    if c1.button("⬅️ Ubah"):
        st.session_state.stage = "order"; st.rerun()
    if c2.button("✅ Sudah Bayar"):
        st.session_state.odata["status"] = "LUNAS (QRIS)"
        st.session_state.odata["waktu"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        st.session_state.stage = "receipt"; st.rerun()

elif st.session_state.stage == "receipt":
    d = st.session_state.odata
    st.success("🎉 Pesanan diproses! Tunjukkan struk ini ke kasir.")
    rows = "".join((f"<div style='display:flex;justify-content:space-between;margin-bottom:4px;'><span>{k} x{q}</span><span>Rp {menu_items[k]['harga']*q:,}</span></div>" for k, q in d["items"].items()))
    st.markdown(f"""
    <div class="receipt-box">
        <div style="text-align:center;border-bottom:1px dashed #A4907C;padding-bottom:8px;margin-bottom:10px;">
            <strong style="font-size:1.1rem;">KOPI NAKULA</strong><br><span>Struk & Riwayat Pembayaran</span>
        </div>
        <div style="font-size:0.8rem;margin-bottom:10px;">
            <div><strong>No. Order :</strong> #{d['id']}</div><div><strong>Waktu     :</strong> {d['waktu']}</div>
            <div><strong>Pelanggan :</strong> {d['nama']}</div><div><strong>Meja      :</strong> {d['meja']}</div>
            <div><strong>Metode    :</strong> {d['metode']}</div><div><strong>Status    :</strong> {d['status']}</div>
        </div>
        <div style="border-top:1px dashed #A4907C;border-bottom:1px dashed #A4907C;padding:8px 0;margin-bottom:8px;font-size:0.85rem;">{rows}</div>
        <div style="font-size:0.85rem;">
            <div style="display:flex;justify-content:space-between;"><span>Subtotal</span><span>Rp {d['sub']:,}</span></div>
            <div style="display:flex;justify-content:space-between;"><span>Pajak (10%)</span><span>Rp {d['tax']:,}</span></div>
            <div style="display:flex;justify-content:space-between;font-weight:bold;font-size:1rem;margin-top:5px;"><span>TOTAL BAYAR</span><span>Rp {d['total']:,}</span></div>
        </div>
        <div style="text-align:center;border-top:1px dashed #A4907C;padding-top:8px;margin-top:10px;font-size:0.8rem;">Terima kasih telah memesan di Kopi Nakula ☕</div>
    </div>""", unsafe_allow_html=True)
    st.write("")
    if st.button("🛍️ Buat Pesanan Baru"):
        st.session_state.cart, st.session_state.stage, st.session_state.odata = {}, "order", {}; st.rerun()

else:
    nama = st.text_input("👤 Nama Pemesan:", placeholder="Ketik nama Anda...")
    meja = st.selectbox("📍 Pilih Meja:", ("Meja 1", "Meja 2", "Meja 3", "Meja 4", "VIP 1"))
    st.markdown("##### 📋 Daftar Menu")
    for item, info in menu_items.items():
        st.markdown(f"""
        <div class="menu-card">
            <img src="{info['img']}" class="menu-img">
            <div>
                <div class="menu-title">{item}</div>
                <div class="menu-desc">{info['desc']}</div>
                <div class="menu-price">Rp {info['harga']:,}</div>
            </div>
        </div>""", unsafe_allow_html=True)
        q = st.session_state.cart.get(item, 0)
        if st.button(f"➕ Tambah ({q})" if q > 0 else "➕ Tambah", key=f"add_{item}"):
            st.session_state.cart[item] = q + 1; st.toast(f"{item} ditambahkan!"); st.rerun()

    st.divider()
    st.markdown("##### 🛒 Ringkasan Pesanan")
    if st.session_state.cart:
        sub = 0
        for item, qty in list(st.session_state.cart.items()):
            hrg = menu_items[item]["harga"] * qty; sub += hrg
            r1, r2 = st.columns((3, 1))
            r1.write(f"**{item}** (x{qty}) — Rp {hrg:,}")
            if r2.button("➖", key=f"min_{item}"):
                if st.session_state.cart[item] > 1: st.session_state.cart[item] -= 1
                else: del st.session_state.cart[item]
                st.rerun()
        tax = int(sub * 0.1); tot = sub + tax
        st.write(f"Subtotal: **Rp {sub:,}** | Pajak (10%): **Rp {tax:,}**")
        st.markdown(f"#### Total Bayar: Rp {tot:,}")

        st.markdown("##### 💳 Pilih Metode Pembayaran")
        p1, p2 = st.columns(2)
        is_qris = st.session_state.pay_choice == "QRIS"
        with p1:
            cls1 = "pay-card-active" if is_qris else "pay-card-idle"
            st.markdown(f'<div class="{cls1}"><div class="p-title">📱 QRIS</div><div class="p-sub">Scan E-Wallet / m-Banking</div></div>', unsafe_allow_html=True)
            if st.button("Pilih QRIS" if not is_qris else "✓ QRIS Dipilih", key="btn_qris"):
                st.session_state.pay_choice = "QRIS"; st.rerun()
        with p2:
            cls2 = "pay-card-active" if not is_qris else "pay-card-idle"
            st.markdown(f'<div class="{cls2}"><div class="p-title">💵 TUNAI</div><div class="p-sub">Bayar Cash di Kasir</div></div>', unsafe_allow_html=True)
            if st.button("Pilih Tunai" if is_qris else "✓ Tunai Dipilih", key="btn_tunai"):
                st.session_state.pay_choice = "TUNAI"; st.rerun()

        st.write("")
        b1, b2 = st.columns((2, 1))
        if b1.button("✅ Kirim Pesanan"):
            if not nama.strip(): st.error("⚠️ Harap isi Nama Pemesan!")
            else:
                metode_label = "QRIS (Scan Barcode)" if is_qris else "Tunai / Cash (Bayar di Kasir)"
                st.session_state.odata = {"id": f"NKL-{random.randint(1000,9999)}", "nama": nama.strip(), "meja": meja, "items": dict(st.session_state.cart), "sub": sub, "tax": tax, "total": tot, "metode": metode_label, "waktu": datetime.now().strftime("%d/%m/%Y %H:%M"), "status": "MENUNGGU PEMBAYARAN TUNAI DI KASIR"}
                st.session_state.stage = "qris" if is_qris else "receipt"; st.rerun()
        if b2.button("🗑️ Hapus"):
            st.session_state.cart = {}; st.rerun()
    else:
        st.info("Keranjang masih kosong. Pilih menu di atas.")
