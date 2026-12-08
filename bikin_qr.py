import qrcode

# Paste link Streamlit Cloud kamu di dalam tanda kutip di bawah ini
url_web = "https://cafetopia.streamlit.app/"

qr = qrcode.QRCode(
    version=1,
    box_size=12,
    border=4,
)
qr.add_data(url_web)
qr.make(fit=True)

# Membuat gambar QR dengan warna cokelat kopi estetik
img = qr.make_image(fill_color="#4A3222", back_color="white")
img.save("qr_meja_kafe.png")

print("Selesai! Gambar QR Code sudah diperbarui di file qr_meja_kafe.png")
