import os
from PIL import Image, ImageFilter

ORIGINAL_DIR = "uploads/original"
BLURRED_DIR = "uploads/blurred"
BLUR_RADIUS = 18


def process_and_blur_image(uploaded_file, item_id: str) -> tuple[str, str]:
    """
    Menyimpan gambar asli ke folder terkunci dan membuat versi blur untuk publik.

    Parameter:
        uploaded_file: File gambar dari st.file_uploader atau path file lokal.
        item_id (str): ID unik laporan barang (contoh: "LF-001").

    Return:
        tuple[str, str]: Pasangan (original_path, blurred_path) dengan slash '/'.
    """
    if uploaded_file is None:
        raise ValueError("File gambar tidak boleh kosong.")

    clean_id = str(item_id).strip()
    if not clean_id:
        raise ValueError("item_id tidak boleh kosong.")

    # Pastikan folder penyimpanan sudah tersedia
    os.makedirs(ORIGINAL_DIR, exist_ok=True)
    os.makedirs(BLURRED_DIR, exist_ok=True)

    # Jika input berupa file-like object (seperti st.file_uploader),
    # kembalikan posisi pointer ke awal agar bisa dibaca penuh
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)

    # Buka gambar dan konversi ke mode RGB agar aman disimpan sebagai JPEG
    # (mencegah OSError pada PNG transparan berformat RGBA / P / LA)
    with Image.open(uploaded_file) as raw_img:
        img = raw_img.convert("RGB")

    original_path = f"{ORIGINAL_DIR}/{clean_id}.jpg"
    blurred_path = f"{BLURRED_DIR}/{clean_id}_blur.jpg"

    # Simpan versi asli (rahasia)
    img.save(original_path, format="JPEG", quality=90)

    # Terapkan GaussianBlur kuat agar detail/teks tidak terbaca publik
    blurred_img = img.filter(ImageFilter.GaussianBlur(radius=BLUR_RADIUS))
    blurred_img.save(blurred_path, format="JPEG", quality=85)

    return original_path, blurred_path
