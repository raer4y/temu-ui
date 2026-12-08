import streamlit as st

from engine.image_vault import process_and_blur_image
from engine.ktm_service import is_valid_ui_npm
from models.constants import CATEGORIES, UI_LOCATIONS
from models.item import FoundReport, LostReport
from storage.json_storage import load_items, save_items


def _next_item_id(items) -> str:
    nums = [int(i.item_id.split("-")[-1]) for i in items if i.item_id.split("-")[-1].isdigit()]
    return f"ITM-{(max(nums, default=0) + 1):03d}"


def _render_auth_gate(sub_text: str, key: str):
    lock_svg = (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>'
        '<path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'
    )
    with st.container(border=True):
        st.markdown(
            "".join([
                '<div class="auth-gate">',
                f'<div class="auth-gate-icon">{lock_svg}</div>',
                '<div class="auth-gate-title">Masuk SSO UI Terlebih Dahulu</div>',
                f'<p class="auth-gate-sub">{sub_text}</p>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )
        _, col_btn, _ = st.columns([1.5, 1.2, 1.5])
        with col_btn:
            if st.button("Masuk SSO UI", key=key, type="primary", use_container_width=True):
                st.session_state["show_sso_page"] = True
                st.rerun()


def _show_smart_matches(new_item, all_items):
    try:
        from engine.matcher import find_potential_matches
        matches = find_potential_matches(new_item, all_items)
        if matches:
            st.info(f"Ditemukan {len(matches)} laporan yang berpotensi cocok:")
            for candidate, score in matches[:3]:
                st.write(f"- **{candidate.title}** ({candidate.location}) — Kecocokan **{score}%**")
    except ImportError:
        pass


def render_report_page(current_user):
    st.markdown(
        '<div class="page-head">'
        '<h2 class="page-title">Lapor Barang</h2>'
        '<span class="page-meta">Laporkan temuan atau kehilangan di area kampus UI</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    if current_user is None:
        _render_auth_gate(
            "Pelaporan hanya dibuka untuk Civitas UI guna mencegah spam dan menjaga validitas data barang.",
            key="sso_gate_report",
        )
        return

    with st.container(border=True):
        st.markdown("**Jenis Laporan**")
        mode = st.segmented_control(
            "Jenis Laporan",
            ["Saya Menemukan Barang", "Saya Kehilangan Barang"],
            default="Saya Menemukan Barang",
            label_visibility="collapsed",
        )
        mode = mode or "Saya Menemukan Barang"

        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Nama Barang", placeholder="Contoh: Tumbler Hitam / KTM UI")
            category = st.selectbox("Kategori", CATEGORIES)
            location = st.selectbox("Lokasi di UI", UI_LOCATIONS)
        with col2:
            location_detail = st.text_input("Detail Spot", placeholder="Contoh: Lantai 2 dekat jendela")
            ktm_npm = None
            if category == "KTM UI":
                ktm_npm = st.text_input("NPM pada KTM (10 digit)", max_chars=10, placeholder="2606123456")

        description = st.text_area(
            "Deskripsi Umum",
            placeholder="Untuk barang temuan, jangan tulis ciri yang rahasia di sini agar tetap aman.",
        )

        if mode == "Saya Menemukan Barang":
            photo = st.file_uploader(
                "Foto Barang (opsional, otomatis disamarkan di publik)",
                type=["jpg", "jpeg", "png"],
            )
            if photo is not None:
                st.image(photo, caption="Pratinjau foto (otomatis di-blur di publik saat dikirim)", width=260)

            secret_question = st.text_input(
                "Pertanyaan Rahasia untuk Verifikasi Pemilik",
                placeholder="Contoh: Ada stiker apa di bagian bawah botol?",
            )
            finder_contact = st.text_input(
                "Kontak WA / LINE kamu (rahasia sampai klaim disetujui)",
                placeholder="0812xxxx / @line_id",
            )
            handoff_label = st.radio(
                "Metode Penyerahan",
                ["Ketemuan langsung setelah terverifikasi", "Titip di Pos Satpam / Resepsionis"],
                horizontal=True,
            )
            dropoff_detail = ""
            if handoff_label.startswith("Titip"):
                dropoff_detail = st.text_input(
                    "Detail Lokasi Penitipan (rahasia sampai klaim disetujui)",
                    placeholder="Contoh: Dititip ke Pak Satpam Lobi Gedung Baru Fasilkom",
                )

            if st.button("Kirim Laporan Temuan", type="primary", use_container_width=True):
                if not title.strip() or not secret_question.strip() or not finder_contact.strip():
                    st.error("Nama barang, pertanyaan rahasia, dan kontak wajib diisi.")
                    return
                if category == "KTM UI" and not is_valid_ui_npm(ktm_npm or ""):
                    st.error("NPM KTM tidak valid (wajib 10 digit NPM UI).")
                    return
                if handoff_label.startswith("Titip") and not dropoff_detail.strip():
                    st.error("Isi detail lokasi penitipan pos.")
                    return

                if photo is not None and getattr(photo, "size", 0) > 5 * 1024 * 1024:
                    st.error("Ukuran foto maksimal 5 MB.")
                    return

                items = load_items()
                item_id = _next_item_id(items)
                orig_path, blur_path = ("", "")
                if photo is not None:
                    orig_path, blur_path = process_and_blur_image(photo, item_id)

                new_item = FoundReport(
                    item_id=item_id,
                    title=title.strip(),
                    category=category,
                    location=location,
                    location_detail=location_detail.strip() or "-",
                    description=description.strip() or "-",
                    reporter_username=current_user.username,
                    reporter_name=current_user.name,
                    reporter_faculty=current_user.faculty,
                    original_img_path=orig_path,
                    blurred_img_path=blur_path,
                    secret_question=secret_question.strip(),
                    handoff_method="SAFE_DROP_OFF" if handoff_label.startswith("Titip") else "DIRECT",
                    finder_contact=finder_contact.strip(),
                    dropoff_location_detail=dropoff_detail.strip(),
                    ktm_npm=ktm_npm.strip() if ktm_npm else None,
                )
                items.append(new_item)
                save_items(items)
                st.success(f"Laporan temuan {item_id} tersimpan.")
                _show_smart_matches(new_item, items)
        else:
            lost_time = st.text_input("Perkiraan Waktu Hilang", placeholder="Contoh: 2026-12-01 13:00")
            owner_contact = st.text_input("Kontak WA / LINE kamu", placeholder="0812xxxx / @line_id")

            if st.button("Kirim Laporan Kehilangan", type="primary", use_container_width=True):
                if not title.strip() or not owner_contact.strip():
                    st.error("Nama barang dan kontak wajib diisi.")
                    return
                if category == "KTM UI" and not is_valid_ui_npm(ktm_npm or ""):
                    st.error("NPM KTM tidak valid (wajib 10 digit NPM UI).")
                    return

                items = load_items()
                item_id = _next_item_id(items)
                new_item = LostReport(
                    item_id=item_id,
                    title=title.strip(),
                    category=category,
                    location=location,
                    location_detail=location_detail.strip() or "-",
                    description=description.strip() or "-",
                    reporter_username=current_user.username,
                    reporter_name=current_user.name,
                    reporter_faculty=current_user.faculty,
                    lost_time_estimate=lost_time.strip() or "-",
                    owner_contact=owner_contact.strip(),
                    ktm_npm=ktm_npm.strip() if ktm_npm else None,
                )
                items.append(new_item)
                save_items(items)
                st.success(f"Laporan kehilangan {item_id} berhasil dipublikasikan.")
                _show_smart_matches(new_item, items)
