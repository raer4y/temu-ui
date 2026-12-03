from collections import Counter
import html
import streamlit as st

from engine.ktm_service import decode_angkatan, find_ktm_by_npm, is_valid_ui_npm, mask_npm
from storage.json_storage import load_items, load_users


def _compute_analytics(items, users):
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


def _render_bars_panel(title: str, subtitle: str, counts: dict[str, int], total_items: int, fill_cls: str):
    rows_html = []
    if counts:
        max_val = max(counts.values()) or 1
        denom = total_items or 1
        for idx, (label, val) in enumerate(list(counts.items())[:6]):
            pct_bar = max(round((val / max_val) * 100, 1), 6.0)
            pct_share = round((val / denom) * 100)
            rows_html.append(
                "".join([
                    '<div class="bar-row">',
                    '<div class="bar-head">',
                    f'<span class="bar-name">{html.escape(label)}</span>',
                    f'<span class="bar-val">{val} laporan ({pct_share}%)</span>',
                    '</div>',
                    '<div class="bar-track">',
                    f'<div class="bar-fill {fill_cls}" style="width:{pct_bar}%;animation-delay:{idx * 80}ms;"></div>',
                    '</div>',
                    '</div>',
                ])
            )
    else:
        rows_html.append('<p class="panel-sub">Belum ada data tercatat.</p>')

    panel_html = "".join([
        '<div class="panel-card">',
        f'<div class="panel-title">{html.escape(title)}</div>',
        f'<div class="panel-sub">{html.escape(subtitle)}</div>',
        "".join(rows_html),
        '</div>',
    ])
    st.markdown(panel_html, unsafe_allow_html=True)


def render_analytics_page():
    items = load_items()
    users = load_users()

    st.markdown(
        '<div class="page-head">'
        '<h2 class="page-title">Cari KTM UI Darurat</h2>'
        '<span class="page-meta"><span class="live-dot"></span>Instant Lookup 10 Digit NPM</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown(
            '<div class="panel-title">Cek Keberadaan KTM Kamu</div>'
            '<div class="panel-sub">Masukkan 10 digit NPM untuk langsung mengecek apakah KTM-mu sudah ditemukan di area kampus.</div>',
            unsafe_allow_html=True,
        )
        col_npm, col_btn = st.columns([3.5, 1], vertical_alignment="center")
        with col_npm:
            target_npm = st.text_input(
                "NPM",
                max_chars=10,
                placeholder="Masukkan 10 digit NPM UI (contoh: 2406123456)",
                label_visibility="collapsed",
            )
        with col_btn:
            cek_clicked = st.button("Cek KTM", type="primary", use_container_width=True)

        if cek_clicked:
            if not is_valid_ui_npm(target_npm):
                st.error("Format NPM tidak valid. Masukkan tepat 10 digit NPM UI.")
            else:
                found_ktms = find_ktm_by_npm(target_npm, items)
                if not found_ktms:
                    st.warning(f"Belum ada laporan aktif untuk NPM {mask_npm(target_npm)}. Buat laporan kehilangan di menu Lapor.")
                else:
                    st.success(f"Ditemukan {len(found_ktms)} laporan aktif untuk {decode_angkatan(target_npm)}.")
                    for ktm in found_ktms:
                        tipe = "DITEMUKAN" if ktm.report_type == "FOUND" else "HILANG"
                        type_cls = "pill-found" if ktm.report_type == "FOUND" else "pill-lost"
                        note = (
                            "Buka menu Radar Barang untuk mengajukan verifikasi klaim KTM ini."
                            if ktm.report_type == "FOUND"
                            else "Pantau terus halaman ini atau cek Radar Barang secara berkala."
                        )
                        result_html = "".join([
                            '<div class="ktm-result">',
                            f'<div class="pill-row"><span class="pill {type_cls}">{tipe}</span>',
                            f'<span class="pill pill-neutral">{html.escape(ktm.status)}</span></div>',
                            f'<div class="card-title">{html.escape(ktm.title)}</div>',
                            f'<div class="card-meta">{html.escape(ktm.location)} • {html.escape(ktm.location_detail)}</div>',
                            f'<div class="card-meta">Pelapor: {html.escape(ktm.reporter_name)} ({html.escape(ktm.reporter_faculty)})</div>',
                            f'<div class="card-meta">{html.escape(note)}</div>',
                            '</div>',
                        ])
                        st.markdown(result_html, unsafe_allow_html=True)

    st.divider()

    stats, loc_counts, cat_counts, top_users, fac_board = _compute_analytics(items, users)

    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            "".join([
                '<div class="kpi-card">',
                '<div class="kpi-label">Total Laporan</div>',
                f'<div class="kpi-val">{stats["total"]}</div>',
                '<div class="kpi-sub">tercatat di sistem</div>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            "".join([
                '<div class="kpi-card" style="animation-delay:60ms;">',
                '<div class="kpi-label">Berhasil Kembali</div>',
                f'<div class="kpi-val">{stats["returned"]}</div>',
                '<div class="kpi-sub">telah diterima pemilik</div>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            "".join([
                '<div class="kpi-card" style="animation-delay:120ms;">',
                '<div class="kpi-label">Recovery Rate</div>',
                f'<div class="kpi-val kpi-val-accent">{stats["recovery_rate"]}%</div>',
                '<div class="kpi-sub">tingkat pengembalian</div>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )

    col_stats, col_lb = st.columns(2, gap="medium")

    with col_stats:
        st.markdown(
            '<div class="page-head">'
            '<h2 class="page-title">Statistik Kampus</h2>'
            '<span class="page-meta">Segitiga Bermuda UI</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        _render_bars_panel(
            "Segitiga Bermuda UI",
            "Titik lokasi dengan laporan terbanyak",
            loc_counts,
            stats["total"],
            "bar-fill-gold",
        )
        _render_bars_panel(
            "Kategori Terbanyak",
            "Jenis barang yang paling sering dilaporkan",
            cat_counts,
            stats["total"],
            "bar-fill-dark",
        )

    with col_lb:
        st.markdown(
            '<div class="page-head">'
            '<h2 class="page-title">Leaderboard Karma</h2>'
            '<span class="page-meta">Civitas paling amanah</span>'
            '</div>',
            unsafe_allow_html=True,
        )

        u_rows = []
        if top_users:
            for rank, u in enumerate(top_users[:5], start=1):
                rank_cls = "rank-top" if rank == 1 else ""
                u_rows.append(
                    "".join([
                        '<div class="lb-row">',
                        '<div class="lb-left">',
                        f'<span class="rank-num {rank_cls}">{rank}</span>',
                        f'<div><div class="lb-name">{html.escape(u.name)}</div>',
                        f'<div class="lb-sub">@{html.escape(u.username)} • {html.escape(u.faculty)}</div></div>',
                        '</div>',
                        f'<span class="karma-pill">{u.karma_points} pts</span>',
                        '</div>',
                    ])
                )
        else:
            u_rows.append('<p class="panel-sub">Belum ada data pengguna.</p>')

        st.markdown(
            "".join([
                '<div class="panel-card">',
                '<div class="panel-title">Top Civitas Amanah</div>',
                '<div class="panel-sub">Poin diperoleh saat berhasil mengembalikan barang</div>',
                "".join(u_rows),
                '</div>',
            ]),
            unsafe_allow_html=True,
        )

        f_rows = []
        if fac_board:
            for rank, (fac, pts) in enumerate(fac_board.items(), start=1):
                rank_cls = "rank-top" if rank == 1 else ""
                f_rows.append(
                    "".join([
                        '<div class="lb-row">',
                        '<div class="lb-left">',
                        f'<span class="rank-num {rank_cls}">{rank}</span>',
                        f'<div><div class="lb-name">{html.escape(fac)}</div>',
                        '<div class="lb-sub">Akumulasi poin seluruh civitas</div></div>',
                        '</div>',
                        f'<span class="karma-pill">{pts} pts</span>',
                        '</div>',
                    ])
                )
        else:
            f_rows.append('<p class="panel-sub">Belum ada data fakultas.</p>')

        st.markdown(
            "".join([
                '<div class="panel-card">',
                '<div class="panel-title">Peringkat Antar-Fakultas</div>',
                '<div class="panel-sub">Kompetisi kejujuran lintas fakultas &amp; unit UI</div>',
                "".join(f_rows),
                '</div>',
            ]),
            unsafe_allow_html=True,
        )
