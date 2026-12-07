from pathlib import Path
import streamlit as st

from models.constants import KARMA_REWARD_RETURNED
from storage.json_storage import (
    load_claims,
    load_items,
    load_users,
    save_claims,
    save_items,
    save_users,
)
from ui.feed_page import _has_image, _wa_link


def _approve_claim(target_claim_id: str, finder_username: str):
    claims = load_claims()
    items = load_items()
    users = load_users()

    target = next((c for c in claims if c.claim_id == target_claim_id), None)
    if target is None:
        return

    target.decide("APPROVED")
    for c in claims:
        if c.item_id == target.item_id and c.claim_id != target.claim_id and c.status == "PENDING":
            c.decide("REJECTED")
    save_claims(claims)

    for item in items:
        if item.item_id == target.item_id:
            item.mark_status("RETURNED")
    save_items(items)

    for u in users:
        if u.username == finder_username:
            u.add_karma(KARMA_REWARD_RETURNED)
            cur = st.session_state.get("current_user")
            if cur and cur.username == u.username:
                st.session_state["current_user"] = u
    save_users(users)


def _reject_claim(target_claim_id: str):
    claims = load_claims()
    items = load_items()

    target = next((c for c in claims if c.claim_id == target_claim_id), None)
    if target is None:
        return

    target.decide("REJECTED")
    save_claims(claims)

    still_pending = any(c.item_id == target.item_id and c.status == "PENDING" for c in claims)
    if not still_pending:
        for item in items:
            if item.item_id == target.item_id and item.status == "CLAIM_PENDING":
                item.mark_status("OPEN")
        save_items(items)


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


def render_claim_page(current_user):
    st.markdown(
        '<div class="page-head">'
        '<h2 class="page-title">Klaim &amp; Verifikasi</h2>'
        '<span class="page-meta">Kelola verifikasi barang temuan dan status klaimmu</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    if current_user is None:
        _render_auth_gate(
            "Masuk untuk memeriksa pengajuan klaim barang temuanmu atau memantau kode pengambilan klaim.",
            key="sso_gate_claim",
        )
        return

    items = load_items()
    claims = load_claims()
    items_by_id = {item.item_id: item for item in items}

    my_found_ids = {
        item.item_id
        for item in items
        if item.report_type == "FOUND" and item.reporter_username == current_user.username
    }
    incoming = [c for c in claims if c.item_id in my_found_ids]
    my_claims = [c for c in claims if c.claimer_username == current_user.username]

    pending_in = sum(1 for c in incoming if c.status == "PENDING")
    tab_in_label = f"Verifikasi Masuk ({pending_in} Menunggu)" if pending_in else "Verifikasi Masuk"
    tab_out_label = f"Status Klaim Saya ({len(my_claims)})" if my_claims else "Status Klaim Saya"

    tab_in, tab_out = st.tabs([tab_in_label, tab_out_label])

    with tab_in:
        if not incoming:
            st.markdown('<div class="empty-box">Belum ada pengajuan klaim untuk barang temuanmu.</div>', unsafe_allow_html=True)

        for claim in incoming:
            item = items_by_id.get(claim.item_id)
            if not item:
                continue
            with st.container(border=True):
                st_cls = "pill-found" if claim.status == "APPROVED" else ("pill-rejected" if claim.status == "REJECTED" else "pill-pending")
                st.markdown(
                    f'<div class="pill-row"><span class="pill pill-neutral">{claim.claim_id}</span><span class="pill {st_cls}">{claim.status}</span></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"#### {item.title}")
                st.write(f"Pengklaim: **{claim.claimer_name}** ({claim.claimer_faculty}) — `{claim.claimer_contact}`")
                st.write(f"Pertanyaanmu: *{item.secret_question}*")
                st.markdown(f"**Jawaban pengklaim:** {claim.secret_answer}")

                if claim.status == "PENDING":
                    col_ok, col_no = st.columns(2)
                    with col_ok:
                        if st.button("Setujui & Buka Kunci", key=f"ok_{claim.claim_id}", type="primary", use_container_width=True):
                            _approve_claim(claim.claim_id, current_user.username)
                            st.rerun()
                    with col_no:
                        if st.button("Tolak", key=f"no_{claim.claim_id}", use_container_width=True):
                            _reject_claim(claim.claim_id)
                            st.rerun()

    with tab_out:
        if not my_claims:
            st.markdown('<div class="empty-box">Kamu belum pernah mengajukan klaim barang.</div>', unsafe_allow_html=True)

        for claim in my_claims:
            item = items_by_id.get(claim.item_id)
            if not item:
                continue
            with st.container(border=True):
                st_cls = "pill-found" if claim.status == "APPROVED" else ("pill-rejected" if claim.status == "REJECTED" else "pill-pending")
                st.markdown(
                    f'<div class="pill-row"><span class="pill pill-neutral">{claim.claim_id}</span><span class="pill {st_cls}">{claim.status}</span></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"#### {item.title}")
                st.write(f"Jawabanmu: *{claim.secret_answer}*")

                if claim.status == "PENDING":
                    st.info("Menunggu penemu memeriksa jawaban verifikasimu.")
                elif claim.status == "REJECTED":
                    st.error("Klaim ditolak oleh penemu.")
                elif claim.status == "APPROVED":
                    st.markdown(
                        f"""
                        <div class="pickup-ticket">
                            <div class="pickup-label">Verifikasi Disetujui • Kode Pengambilan</div>
                            <div class="pickup-code">TMU-{claim.claim_id}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    if _has_image(item.original_img_path):
                        st.image(item.original_img_path, caption="Foto Asli (Terbuka)", use_container_width=True)
                    st.markdown(f"**Kontak Penemu:** `{item.finder_contact}`")
                    wa_url = _wa_link(item.finder_contact)
                    if wa_url:
                        st.link_button("Hubungi Penemu via WhatsApp", wa_url, use_container_width=True)
                    if item.handoff_method == "SAFE_DROP_OFF" and item.dropoff_location_detail:
                        st.markdown(f"**Lokasi Penitipan Pos:** {item.dropoff_location_detail}")
                    else:
                        st.caption("Metode penyerahan: Ketemuan langsung di kampus.")
