import os
from io import BytesIO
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

    # Kembalikan pointer ke awal jika input berupa file-like object
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)

    # Buka gambar dan konversi ke mode RGB agar aman disimpan sebagai JPEG
    # (mencegah OSError pada PNG transparan berformat RGBA / P / LA)
    with Image.open(uploaded_file) as raw_img:
        img = raw_img.convert("RGB")

    # Terapkan GaussianBlur kuat agar detail/teks tidak terbaca publik
    blurred_img = img.filter(ImageFilter.GaussianBlur(radius=BLUR_RADIUS))

    use_supabase = False
    try:
        from storage.supabase_client import is_supabase_enabled, upload_image_bytes

        use_supabase = is_supabase_enabled()
    except ImportError:
        use_supabase = False

    if use_supabase:
        orig_buf = BytesIO()
        img.save(orig_buf, format="JPEG", quality=90)
        blur_buf = BytesIO()
        blurred_img.save(blur_buf, format="JPEG", quality=85)
        orig_url = upload_image_bytes(f"original/{clean_id}.jpg", orig_buf.getvalue())
        blur_url = upload_image_bytes(f"blurred/{clean_id}_blur.jpg", blur_buf.getvalue())
        return orig_url, blur_url

    # Pastikan folder penyimpanan lokal sudah tersedia
    os.makedirs(ORIGINAL_DIR, exist_ok=True)
    os.makedirs(BLURRED_DIR, exist_ok=True)

    original_path = f"{ORIGINAL_DIR}/{clean_id}.jpg"
    blurred_path = f"{BLURRED_DIR}/{clean_id}_blur.jpg"

    img.save(original_path, format="JPEG", quality=90)
    blurred_img.save(blurred_path, format="JPEG", quality=85)

    return original_path, blurred_path
