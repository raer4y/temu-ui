from pathlib import Path
import streamlit as st

from ui.home_page import render_home_page
from ui.feed_page import render_feed_page
from ui.sso_page import render_sso_page
from ui.report_page import render_report_page
from ui.claim_page import render_claim_page
from ui.analytics_page import render_analytics_page

st.set_page_config(
    page_title="TEMU.UI | Lost & Found",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def load_css():
    css_path = Path("assets/style.css")
    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def render_navbar():
    if "current_user" not in st.session_state:
        st.session_state["current_user"] = None
    if "nav_menu" not in st.session_state:
        st.session_state["nav_menu"] = "Beranda"
    if "pending_menu" in st.session_state:
        st.session_state["nav_menu"] = st.session_state.pop("pending_menu")

    user = st.session_state["current_user"]
    col_brand, col_nav, col_auth = st.columns([1.8, 5.4, 1.8], vertical_alignment="center")
    with col_brand:
        pixel_logo = (
            '<svg class="nav-pixel-logo" width="22" height="22" viewBox="0 0 16 16" '
            'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="4" y="2" width="4" height="6" fill="#FACC15"/>'
            '<rect x="3" y="3" width="6" height="4" fill="#FACC15"/>'
            '<rect x="4" y="3" width="2" height="1" fill="#FFFFFF"/>'
            '<rect x="4" y="4" width="1" height="1" fill="#FFFFFF"/>'
            '<rect x="4" y="1" width="4" height="1" fill="#09090B"/>'
            '<rect x="4" y="8" width="4" height="1" fill="#09090B"/>'
            '<rect x="2" y="3" width="1" height="4" fill="#09090B"/>'
            '<rect x="9" y="3" width="1" height="4" fill="#09090B"/>'
            '<rect x="3" y="2" width="1" height="1" fill="#09090B"/>'
            '<rect x="8" y="2" width="1" height="1" fill="#09090B"/>'
            '<rect x="3" y="7" width="1" height="1" fill="#09090B"/>'
            '<rect x="8" y="7" width="1" height="1" fill="#09090B"/>'
            '<rect x="8" y="8" width="2" height="2" fill="#09090B"/>'
            '<rect x="9" y="9" width="2" height="2" fill="#09090B"/>'
            '<rect x="10" y="10" width="2" height="2" fill="#09090B"/>'
            '<rect x="11" y="11" width="2" height="2" fill="#09090B"/>'
            '<rect x="12" y="12" width="2" height="2" fill="#09090B"/>'
            '</svg>'
        )
        st.markdown(
            f'<div class="nav-brand">{pixel_logo}TEMU.UI</div>',
            unsafe_allow_html=True,
        )
    with col_nav:
        menu = st.segmented_control(
            "Menu",
            ["Beranda", "Radar Barang", "Lapor", "Klaim Barang", "Cari KTM & Statistik"],
            key="nav_menu",
            label_visibility="collapsed",
        )
    with col_auth:
        if user is None:
            if st.button("Masuk SSO UI", type="primary", use_container_width=True):
                st.session_state["show_sso_page"] = True
                st.rerun()
        else:
            with st.popover(f"@{user.username}", use_container_width=True):
                st.markdown(f"**{user.name}**")
                st.caption(f"{user.faculty} • {user.karma_points} Makara Karma")
                st.divider()
                if st.button("Keluar", use_container_width=True):
                    st.session_state["current_user"] = None
                    st.rerun()

    st.divider()
    return menu or "Beranda"


def _render_app(demo_mode: bool):
    prev = st.session_state.get("demo_mode")
    if prev is not None and prev != demo_mode:
        st.session_state["current_user"] = None
        st.session_state["show_sso_page"] = False
    st.session_state["demo_mode"] = demo_mode

    load_css()

    if st.session_state.get("show_sso_page"):
        render_sso_page()
        return

    if demo_mode:
        st.markdown(
            '<div class="demo-bar">'
            '<span><strong>Mode Demo</strong> — 20 laporan simulasi &amp; foto auto-blur. '
            'Login: <code>budi_fasilkom</code> (Mahasiswa) / <code>pak_herman_satpam</code> (Satpam) • pw: <code>123456</code></span>'
            '<a class="demo-bar-link" href="/" target="_self">Buka Mode Utama</a>'
            '</div>',
            unsafe_allow_html=True,
        )

    menu = render_navbar()

    if menu == "Beranda":
        render_home_page(st.session_state.get("current_user"))
    elif menu == "Radar Barang":
        render_feed_page(st.session_state.get("current_user"))
    elif menu == "Lapor":
        render_report_page(st.session_state.get("current_user"))
    elif menu == "Klaim Barang":
        render_claim_page(st.session_state.get("current_user"))
    elif menu == "Cari KTM & Statistik":
        render_analytics_page()


def _page_main():
    _render_app(demo_mode=False)


def _page_demo():
    _render_app(demo_mode=True)


def main():
    pg = st.navigation(
        [
            st.Page(_page_main, title="TEMU.UI | Lost & Found", url_path="", default=True),
            st.Page(_page_demo, title="TEMU.UI | Demo", url_path="demo"),
        ],
        position="hidden",
    )
    pg.run()


if __name__ == "__main__":
    main()