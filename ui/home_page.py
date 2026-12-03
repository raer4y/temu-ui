import streamlit as st

from storage.json_storage import load_items, load_users


def render_home_page(current_user):
    items = load_items()
    users = load_users()

    total_items = len(items)
    returned_items = sum(1 for item in items if item.status == "RETURNED")
    total_karma = sum(u.karma_points for u in users)

    hero_html = "".join([
        '<div class="lp-hero">',
        '<h1 class="lp-headline">Barang hilang di kampus?<br><span class="lp-highlight">Temukan kembali</span> dengan aman.</h1>',
        '<p class="lp-sub">Platform Lost &amp; Found terpusat untuk area UI dengan proteksi foto blur, verifikasi pertanyaan rahasia, dan pelacakan KTM darurat.</p>',
        '</div>',
    ])
    st.markdown(hero_html, unsafe_allow_html=True)

    _, col_cta1, col_cta2, _ = st.columns([1.5, 1.2, 1.2, 1.5])
    with col_cta1:
        if st.button("Jelajahi Radar Barang", type="primary", use_container_width=True):
            st.session_state["pending_menu"] = "Radar Barang"
            st.rerun()
    with col_cta2:
        cta_label = "Lapor Barang" if current_user else "Masuk & Lapor"
        if st.button(cta_label, use_container_width=True):
            if current_user:
                st.session_state["pending_menu"] = "Lapor"
            else:
                st.session_state["show_sso_page"] = True
            st.rerun()

    stats_html = "".join([
        '<div class="lp-stats-strip">',
        f'<div class="lp-stat-item"><div class="lp-stat-num">{total_items}</div><div class="lp-stat-lbl">Laporan Tercatat</div></div>',
        f'<div class="lp-stat-item"><div class="lp-stat-num">{returned_items}</div><div class="lp-stat-lbl">Berhasil Kembali</div></div>',
        f'<div class="lp-stat-item"><div class="lp-stat-num">{total_karma}</div><div class="lp-stat-lbl">Total Makara Karma</div></div>',
        '</div>',
    ])
    st.markdown(stats_html, unsafe_allow_html=True)

    svg_shield = (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
    )
    svg_card = (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg>'
    )
    svg_award = (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg>'
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            "".join([
                '<div class="bento-card">',
                f'<div class="bento-top"><span class="bento-icon">{svg_shield}</span><span class="bento-num">Privasi</span></div>',
                '<div class="bento-title">Auto-Blur &amp; Verifikasi Rahasia</div>',
                '<p class="bento-desc">Foto barang temuan otomatis disamarkan di publik. Foto asli dan kontak baru terbuka setelah jawaban verifikasi disetujui.</p>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            "".join([
                '<div class="bento-card" style="animation-delay:70ms;">',
                f'<div class="bento-top"><span class="bento-icon">{svg_card}</span><span class="bento-num">Darurat</span></div>',
                '<div class="bento-title">Cari KTM Darurat 10 Digit</div>',
                '<p class="bento-desc">NPM pada kartu KTM otomatis disensor demi privasi, namun pemilik dapat langsung mencarinya dalam hitungan detik.</p>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            "".join([
                '<div class="bento-card" style="animation-delay:140ms;">',
                f'<div class="bento-top"><span class="bento-icon">{svg_award}</span><span class="bento-num">Komunitas</span></div>',
                '<div class="bento-title">Pos Aman &amp; Makara Karma</div>',
                '<p class="bento-desc">Pilih ketemuan atau titip di pos satpam. Setiap pengembalian sukses memberi poin Makara Karma untuk fakultasmu.</p>',
                '</div>',
            ]),
            unsafe_allow_html=True,
        )

    steps_html = "".join([
        '<div class="step-strip">',
        '<div class="step-item"><div class="step-tag">01 / LAPOR</div><div class="step-title">Unggah Barang</div><p class="step-desc">Laporkan barang hilang atau temuan dengan lokasi spesifik di kampus UI.</p></div>',
        '<div class="step-item"><div class="step-tag">02 / VERIFIKASI</div><div class="step-title">Jawab Ciri Rahasia</div><p class="step-desc">Cegah klaim palsu dengan pertanyaan verifikasi khusus dari penemu barang.</p></div>',
        '<div class="step-item"><div class="step-tag">03 / AMBIL</div><div class="step-title">Buka Kunci &amp; Ambil</div><p class="step-desc">Dapatkan kode pengambilan, kontak penemu, serta detail pos penitipan.</p></div>',
        '</div>',
        '<div class="lp-footer">TEMU.UI • Proyek Kelompok DDP 1 Fasilkom Universitas Indonesia</div>',
    ])
    st.markdown(steps_html, unsafe_allow_html=True)
