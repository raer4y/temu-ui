import html
from pathlib import Path
import streamlit as st

from models.claim import Claim
from models.constants import CATEGORIES, UI_LOCATIONS
from storage.json_storage import load_claims, load_items, save_claims, save_items
from engine.ktm_service import decode_angkatan, mask_npm


def _card_placeholder_svg(category: str) -> str:
    if category == "KTM UI":
        return (
            '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="2" y="5" width="20" height="14" rx="2"/>'
            '<circle cx="8" cy="12" r="2"/>'
            '<line x1="13" y1="10" x2="19" y2="10"/>'
            '<line x1="13" y1="14" x2="17" y2="14"/></svg>'
        )
    if category == "Tumbler / Botol Minum":
        return (
            '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M9 3h6v3l1.5 2.5V19a2 2 0 0 1-2 2h-5a2 2 0 0 1-2-2V8.5L9 6V3z"/>'
            '<line x1="9" y1="6" x2="15" y2="6"/></svg>'
        )
    if category == "Charger / Elektronik":
        return (
            '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/></svg>'
        )
    return (
        '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/>'
        '<path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>'
    )


def _has_image(path: str) -> bool:
    return bool(path and (path.startswith(("http://", "https://")) or Path(path).exists()))


def _wa_link(contact: str) -> str | None:
    cleaned = contact.strip()
    for ch in (" ", "-", "(", ")"):
        cleaned = cleaned.replace(ch, "")
    if cleaned.startswith("+"):
        cleaned = cleaned[1:]
    if not cleaned.isdigit():
        return None
    if cleaned.startswith("08"):
        cleaned = "62" + cleaned[1:]
    elif not cleaned.startswith("628"):
        return None
    if 10 <= len(cleaned) <= 15:
        return f"https://wa.me/{cleaned}"
    return None


def _next_claim_id(claims: list[Claim]) -> str:
    nums = [int(c.claim_id.split("-")[-1]) for c in claims if c.claim_id.split("-")[-1].isdigit()]
    return f"CLM-{(max(nums, default=0) + 1):03d}"


def _can_view_original(item, current_user, claims: list[Claim]) -> bool:
    if current_user is None or item.report_type != "FOUND":
        return False
    if current_user.username == item.reporter_username:
        return True
    return any(
        c.item_id == item.item_id
        and c.claimer_username == current_user.username
        and c.status == "APPROVED"
        for c in claims
    )


def _render_found_claim_form(item, current_user, key_prefix: str):
    if current_user is None:
        st.warning("Silakan masuk akun terlebih dahulu di pojok kanan atas.")
        return
    st.markdown(f"**Pertanyaan Verifikasi:** {item.secret_question}")
    with st.form(f"{key_prefix}_claim_form_{item.item_id}"):
        answer = st.text_input("Jawabanmu")
        contact = st.text_input("Kontak WA / LINE kamu")
        if st.form_submit_button("Kirim Klaim", use_container_width=True):
            if not answer.strip() or not contact.strip():
                st.error("Jawaban dan kontak wajib diisi.")
                return
            claims = load_claims()
            claims.append(
                Claim(
                    claim_id=_next_claim_id(claims),
                    item_id=item.item_id,
                    claimer_username=current_user.username,
                    claimer_name=current_user.name,
                    claimer_faculty=current_user.faculty,
                    claimer_contact=contact.strip(),
                    secret_answer=answer.strip(),
                )
            )
            save_claims(claims)
            if item.status == "OPEN":
                all_items = load_items()
                for it in all_items:
                    if it.item_id == item.item_id and it.status == "OPEN":
                        it.mark_status("CLAIM_PENDING")
                save_items(all_items)
            st.success("Klaim terkirim. Cek progres di menu Klaim Barang.")


@st.dialog("Detail Laporan", width="large")
def _show_item_detail(item, current_user, can_see_original: bool):
    if item.report_type == "FOUND":
        if can_see_original and _has_image(item.original_img_path):
            st.image(item.original_img_path, use_container_width=True)
            st.caption("Foto asli terbuka (akses penemu / pemilik terverifikasi).")
        elif _has_image(item.blurred_img_path):
            st.image(item.blurred_img_path, use_container_width=True)
            st.caption("Foto disamarkan untuk mencegah klaim palsu. Foto asli terbuka otomatis setelah klaim disetujui.")

    label = "DITEMUKAN" if item.report_type == "FOUND" else "HILANG"
    type_cls = "pill-found" if item.report_type == "FOUND" else "pill-lost"
    status_cls = "pill-returned" if item.status == "RETURNED" else "pill-neutral"
    badges_html = "".join([
        '<div class="pill-row">',
        f'<span class="pill {type_cls}">{label}</span>',
        f'<span class="pill {status_cls}">{html.escape(item.status)}</span>',
        f'<span class="pill pill-neutral">{html.escape(item.category)}</span>',
        f'<span class="pill pill-neutral">{html.escape(item.item_id)}</span>',
        '</div>',
    ])
    st.markdown(badges_html, unsafe_allow_html=True)
    st.markdown(f"### {item.title}")

    if item.category == "KTM UI" and item.ktm_npm:
        st.markdown(
            f'<div class="card-ktm">{html.escape(decode_angkatan(item.ktm_npm))} • '
            f'NPM {html.escape(mask_npm(item.ktm_npm))}</div>',
            unsafe_allow_html=True,
        )

    st.write(item.description)
    st.markdown(f"**Lokasi:** {item.location} — {item.location_detail}")
    st.markdown(f"**Pelapor:** {item.reporter_name} ({item.reporter_faculty})")
    st.caption(f"Waktu lapor: {item.created_at}")

    if item.report_type == "LOST":
        st.caption(f"Perkiraan hilang: {item.lost_time_estimate}")
        st.divider()
        if current_user is None:
            st.info("Masuk SSO UI terlebih dahulu untuk melihat kontak pemilik.")
        else:
            st.markdown(f"**Kontak Pemilik:** `{item.owner_contact}`")
            wa_url = _wa_link(item.owner_contact)
            if wa_url:
                st.link_button("Chat via WhatsApp", wa_url, use_container_width=True)
    elif item.report_type == "FOUND":
        handoff_text = (
            "Titip di Pos Aman / Satpam UI"
            if item.handoff_method == "SAFE_DROP_OFF"
            else "Ketemuan langsung di kampus"
        )
        st.markdown(f"**Metode penyerahan:** {handoff_text}")

        if can_see_original:
            st.divider()
            st.markdown(f"**Kontak Penemu:** `{item.finder_contact}`")
            wa_url = _wa_link(item.finder_contact)
            if wa_url:
                st.link_button("Chat via WhatsApp", wa_url, use_container_width=True)
            if item.handoff_method == "SAFE_DROP_OFF" and item.dropoff_location_detail:
                st.markdown(f"**Lokasi Penitipan Pos:** {item.dropoff_location_detail}")
        elif item.status != "RETURNED":
            st.divider()
            st.markdown("**Ajukan Klaim Barang Ini**")
            _render_found_claim_form(item, current_user, "modal")


def render_feed_page(current_user):
    col_type, col_cat, col_loc, col_q = st.columns([1.2, 1.5, 1.5, 1.8])
    with col_type:
        type_filter = st.selectbox("Tipe", ["Tipe: Semua", "Tipe: Ditemukan", "Tipe: Hilang"], label_visibility="collapsed")
    with col_cat:
        cat_filter = st.selectbox("Kategori", ["Kategori: Semua"] + CATEGORIES, label_visibility="collapsed")
    with col_loc:
        loc_filter = st.selectbox("Lokasi", ["Lokasi: Semua"] + UI_LOCATIONS, label_visibility="collapsed")
    with col_q:
        query = st.text_input("Cari barang", placeholder="Cari tumbler, KTM, charger...", label_visibility="collapsed")

    hide_returned = st.toggle("Sembunyikan yang sudah dikembalikan", value=False)

    items = load_items()
    claims = load_claims()
    filtered = []
    for item in items:
        if hide_returned and item.status == "RETURNED":
            continue
        if type_filter == "Tipe: Ditemukan" and item.report_type != "FOUND":
            continue
        if type_filter == "Tipe: Hilang" and item.report_type != "LOST":
            continue
        if cat_filter != "Kategori: Semua" and item.category != cat_filter:
            continue
        if loc_filter != "Lokasi: Semua" and item.location != loc_filter:
            continue
        if query.strip():
            q = query.strip().lower()
            if q not in item.title.lower() and q not in item.description.lower():
                continue
        filtered.append(item)

    st.markdown(
        '<div class="page-head">'
        '<h2 class="page-title">Radar Barang</h2>'
        f'<span class="page-meta"><span class="live-dot"></span>{len(filtered)} laporan ditampilkan</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    if not filtered:
        st.markdown('<div class="empty-box">Tidak ada laporan yang cocok dengan filter saat ini.</div>', unsafe_allow_html=True)
        return

    cols = st.columns(3)
    for idx, item in enumerate(filtered):
        with cols[idx % 3]:
            with st.container(border=True):
                label = "DITEMUKAN" if item.report_type == "FOUND" else "HILANG"
                type_cls = "pill-found" if item.report_type == "FOUND" else "pill-lost"
                status_cls = "pill-returned" if item.status == "RETURNED" else "pill-neutral"
                has_blur = item.report_type == "FOUND" and _has_image(item.blurred_img_path)

                if has_blur:
                    st.image(item.blurred_img_path, use_container_width=True)
                    st.markdown(
                        f'<div class="pill-row"><span class="pill {type_cls}">{label}</span>'
                        f'<span class="pill pill-neutral">{html.escape(item.category)}</span></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    svg = _card_placeholder_svg(item.category)
                    st.markdown(
                        "".join([
                            f'<div class="card-thumb card-anim" style="animation-delay:{idx * 60}ms;">',
                            f'<div class="card-thumb-badge"><span class="pill {type_cls}">{label}</span></div>',
                            svg,
                            '</div>',
                        ]),
                        unsafe_allow_html=True,
                    )

                ktm_html = ""
                if item.category == "KTM UI" and item.ktm_npm:
                    ktm_html = (
                        f'<div class="card-ktm">{html.escape(decode_angkatan(item.ktm_npm))} • '
                        f'NPM {html.escape(mask_npm(item.ktm_npm))}</div>'
                    )

                card_html = "".join([
                    f'<div class="card-body card-anim" style="animation-delay:{idx * 60}ms;">',
                    '<div class="card-title-row">',
                    f'<div class="card-title">{html.escape(item.title)}</div>',
                    f'<span class="pill {status_cls}">{html.escape(item.status)}</span>',
                    '</div>',
                    ktm_html,
                    f'<p class="card-desc">{html.escape(item.description)}</p>',
                    f'<div class="card-meta">{html.escape(item.location)} • {html.escape(item.location_detail)}</div>',
                    f'<div class="card-meta">Oleh {html.escape(item.reporter_name)} ({html.escape(item.reporter_faculty)})</div>',
                    '</div>',
                ])
                st.markdown(card_html, unsafe_allow_html=True)

                can_see_orig = _can_view_original(item, current_user, claims)
                col_det, col_act = st.columns([1, 1.4])
                with col_det:
                    if st.button("Detail", key=f"detail_{item.item_id}", use_container_width=True):
                        _show_item_detail(item, current_user, can_see_orig)
                with col_act:
                    if item.status == "RETURNED":
                        st.markdown('<div class="card-done" style="margin-top:0;">Sudah kembali</div>', unsafe_allow_html=True)
                    elif current_user is not None and current_user.username == item.reporter_username:
                        with st.popover("Kelola", use_container_width=True):
                            if item.report_type == "LOST":
                                if st.button("Tandai Sudah Ketemu", key=f"done_{item.item_id}", type="primary", use_container_width=True):
                                    item.mark_status("RETURNED")
                                    save_items(items)
                                    st.rerun()
                            if st.button("Hapus Laporan", key=f"del_{item.item_id}", use_container_width=True):
                                remaining_items = [x for x in items if x.item_id != item.item_id]
                                remaining_claims = [c for c in claims if c.item_id != item.item_id]
                                save_items(remaining_items)
                                save_claims(remaining_claims)
                                st.rerun()
                    elif item.report_type == "FOUND":
                        with st.popover("Klaim", use_container_width=True):
                            _render_found_claim_form(item, current_user, "card")
                    elif item.report_type == "LOST":
                        with st.popover("Hubungi", use_container_width=True):
                            if current_user is None:
                                st.warning("Khusus untuk Civitas UI. Masuk SSO UI dulu untuk melihat kontak pemilik.")
                            else:
                                st.write(f"Kontak Pemilik: **{item.owner_contact}**")
                                wa_url = _wa_link(item.owner_contact)
                                if wa_url:
                                    st.link_button("Chat via WhatsApp", wa_url, use_container_width=True)
                                st.caption(f"Perkiraan hilang: {item.lost_time_estimate}")
                                st.caption("Gunakan kontak ini hanya untuk mengembalikan barang.")