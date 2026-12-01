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


def _approve_claim(target_claim_id: str, finder_username: str):
    """Menyetujui klaim, menolak klaim lain untuk barang sama, dan memberi reward karma."""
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
    """Menolak klaim dan mengembalikan status barang ke OPEN jika tidak ada klaim PENDING lain."""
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


def render_claim_page(current_user):
    """Menampilkan halaman verifikasi masuk (penemu) dan status klaim saya (pengklaim)."""
    st.subheader("Klaim Barang")

    if current_user is None:
        st.warning("Silakan masuk SSO UI dulu untuk melihat verifikasi dan status klaim.")
        return

    items = load_items()
    claims = load_claims()
    items_by_id = {item.item_id: item for item in items}

    tab_in, tab_out = st.tabs(["Verifikasi Masuk", "Status Klaim Saya"])

    with tab_in:
        my_found_ids = {
            item.item_id
            for item in items
            if item.report_type == "FOUND" and item.reporter_username == current_user.username
        }
        incoming = [c for c in claims if c.item_id in my_found_ids]

        if not incoming:
            st.caption("Belum ada pengajuan klaim untuk barang temuanmu.")

        for claim in incoming:
            item = items_by_id.get(claim.item_id)
            if not item:
                continue
            with st.container(border=True):
                st.caption(f"{claim.claim_id} • Status: **{claim.status}**")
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
        my_claims = [c for c in claims if c.claimer_username == current_user.username]

        if not my_claims:
            st.caption("Kamu belum pernah mengajukan klaim barang.")

        for claim in my_claims:
            item = items_by_id.get(claim.item_id)
            if not item:
                continue
            with st.container(border=True):
                st.caption(f"{claim.claim_id} • Status: **{claim.status}**")
                st.markdown(f"#### {item.title}")
                st.write(f"Jawabanmu: *{claim.secret_answer}*")

                if claim.status == "PENDING":
                    st.info("Menunggu penemu memeriksa jawaban verifikasimu.")
                elif claim.status == "REJECTED":
                    st.error("Klaim ditolak oleh penemu.")
                elif claim.status == "APPROVED":
                    st.success(f"Verifikasi disetujui! Kode Pengambilan: **TMU-{claim.claim_id}**")
                    if item.original_img_path and Path(item.original_img_path).exists():
                        st.image(item.original_img_path, caption="Foto Asli (Terbuka)", use_container_width=True)
                    st.markdown(f"**Kontak Penemu:** `{item.finder_contact}`")
                    if item.handoff_method == "SAFE_DROP_OFF" and item.dropoff_location_detail:
                        st.markdown(f"**Lokasi Penitipan Pos:** {item.dropoff_location_detail}")
                    else:
                        st.caption("Metode penyerahan: Ketemuan langsung di kampus.")
