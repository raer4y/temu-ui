from collections import Counter
import streamlit as st

from engine.ktm_service import decode_angkatan, find_ktm_by_npm, is_valid_ui_npm, mask_npm
from storage.json_storage import load_items, load_users


def _compute_analytics(items, users):
    """Menghitung statistik laporan dan leaderboard karma (pakai engine.analytics jika tersedia)."""
    try:
        from engine.analytics import (
            get_bermuda_locations,
            get_faculty_karma_leaderboard,
            get_karma_leaderboard,
            get_recovery_stats,
            get_top_categories,
        )

        return (
            get_recovery_stats(items),
            get_bermuda_locations(items),
            get_top_categories(items),
            get_karma_leaderboard(users),
            get_faculty_karma_leaderboard(users),
        )
    except ImportError:
        total = len(items)
        returned = sum(1 for i in items if i.status == "RETURNED")
        stats = {
            "total": total,
            "returned": returned,
            "open": total - returned,
            "recovery_rate": round((returned / total) * 100, 1) if total else 0.0,
        }
        loc_counts = dict(Counter(i.location for i in items).most_common())
        cat_counts = dict(Counter(i.category for i in items).most_common())
        top_users = sorted(users, key=lambda u: u.karma_points, reverse=True)
        fac_totals: dict[str, int] = {}
        for u in users:
            fac_totals[u.faculty] = fac_totals.get(u.faculty, 0) + u.karma_points
        fac_board = dict(sorted(fac_totals.items(), key=lambda x: x[1], reverse=True))
        return stats, loc_counts, cat_counts, top_users, fac_board


def render_analytics_page():
    """Menampilkan fitur Cari KTM Darurat, Segitiga Bermuda UI, dan Leaderboard Makara Karma."""
    items = load_items()
    users = load_users()

    st.subheader("Cari KTM UI Darurat")
    st.caption("Masukkan 10 digit NPM untuk mengecek apakah KTM-mu sudah ditemukan di kampus.")

    col_npm, col_btn = st.columns([3, 1], vertical_alignment="bottom")
    with col_npm:
        target_npm = st.text_input("NPM (10 digit)", max_chars=10, placeholder="Contoh: 2406123456")
    with col_btn:
        cek_clicked = st.button("Cek KTM Saya", type="primary", use_container_width=True)

    if cek_clicked:
        if not is_valid_ui_npm(target_npm):
            st.error("Format NPM tidak valid. Masukkan tepat 10 digit NPM UI.")
        else:
            found_ktms = find_ktm_by_npm(target_npm, items)
            if not found_ktms:
                st.warning(f"Belum ada laporan aktif untuk NPM {mask_npm(target_npm)}. Buat laporan di menu Lapor.")
            else:
                st.success(f"Ditemukan {len(found_ktms)} laporan aktif untuk {decode_angkatan(target_npm)}.")
                for ktm in found_ktms:
                    with st.container(border=True):
                        tipe = "DITEMUKAN" if ktm.report_type == "FOUND" else "HILANG"
                        st.markdown(f"**[{tipe}] {ktm.title}** — Status: `{ktm.status}`")
                        st.caption(f"Lokasi: {ktm.location} ({ktm.location_detail}) • Pelapor: {ktm.reporter_name}")
                        if ktm.report_type == "FOUND":
                            st.caption("Buka menu Radar Barang untuk mengajukan verifikasi klaim KTM ini.")

    st.divider()

    st.subheader("Statistik & Segitiga Bermuda UI")
    stats, loc_counts, cat_counts, top_users, fac_board = _compute_analytics(items, users)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Total Laporan", stats["total"], border=True)
    with m2:
        st.metric("Berhasil Kembali", stats["returned"], border=True)
    with m3:
        st.metric("Recovery Rate", f"{stats['recovery_rate']}%", border=True)

    col_loc, col_cat = st.columns(2)
    with col_loc:
        st.markdown("**Lokasi Paling Rawan Kehilangan**")
        if loc_counts:
            st.bar_chart(loc_counts, color="#EAB308")
        else:
            st.caption("Belum ada data lokasi.")
    with col_cat:
        st.markdown("**Kategori Barang Terbanyak**")
        if cat_counts:
            st.bar_chart(cat_counts, color="#111827")
        else:
            st.caption("Belum ada data kategori.")

    st.divider()

    st.subheader("Leaderboard Makara Karma")
    col_u, col_f = st.columns(2)

    with col_u:
        st.markdown("**Top Civitas Paling Amanah**")
        if top_users:
            for rank, u in enumerate(top_users[:5], start=1):
                with st.container(border=True):
                    st.markdown(f"**#{rank} {u.name}** (`@{u.username}`)")
                    st.caption(f"{u.faculty} • **{u.karma_points} Poin Karma**")
        else:
            st.caption("Belum ada data pengguna.")

    with col_f:
        st.markdown("**Peringkat Kejujuran Antar-Fakultas**")
        if fac_board:
            for rank, (fac, pts) in enumerate(fac_board.items(), start=1):
                with st.container(border=True):
                    st.markdown(f"**#{rank} {fac}**")
                    st.caption(f"Total: **{pts} Poin Karma**")
        else:
            st.caption("Belum ada data fakultas.")
