from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.item import ItemReport

STOPWORDS = {
    "di",
    "ke",
    "dari",
    "yang",
    "dan",
    "atau",
    "ada",
    "warna",
    "hilang",
    "ketemu",
    "ditemukan",
    "tertinggal",
    "dekat",
    "sekitar",
    "pada",
    "ini",
    "itu",
    "dengan",
    "untuk",
    "nya",
}

# Peta zona berdekatan di lingkungan kampus UI
UI_PROXIMITY_ZONES: dict[str, str] = {
    "Fasilkom (Gedung Lama)": "ZONA_BARAT",
    "Fasilkom (Gedung Baru)": "ZONA_BARAT",
    "Kantin Pacil / Fasilkom": "ZONA_BARAT",
    "FT / Kansas": "ZONA_BARAT",
    "Vokasi": "ZONA_BARAT",
    "Perpustakaan Pusat (Perpusat)": "ZONA_TENGAH",
    "Balairung / Rektorat": "ZONA_TENGAH",
    "Masjid UI": "ZONA_TENGAH",
    "FEB": "ZONA_TIMUR",
    "FIB / Takor": "ZONA_TIMUR",
    "FISIP / Dallas": "ZONA_TIMUR",
    "FMIPA": "ZONA_SAINS_KES",
    "RIK / RSUI": "ZONA_SAINS_KES",
    "Halte Stasiun UI": "ZONA_TRANSIT",
    "Halte Pondok Cina (Pocin)": "ZONA_TRANSIT",
    "Asrama UI": "ZONA_TRANSIT",
    "Bikun Merah": "ZONA_BIKUN",
    "Bikun Biru": "ZONA_BIKUN",
}

MIN_MATCH_SCORE = 35
MAX_RESULTS = 5


def _get_field(item, field: str, default=None):
    """Membaca atribut dari objek ItemReport maupun dictionary dummy."""
    if isinstance(item, dict):
        return item.get(field, default)
    return getattr(item, field, default)


def _extract_keywords(title: str, description: str) -> set[str]:
    """Mengubah judul dan deskripsi menjadi himpunan kata kunci tanpa stopwords."""
    combined = f"{title or ''} {description or ''}".lower()
    tokens = re.findall(r"[a-z0-9]+", combined)
    return {word for word in tokens if word not in STOPWORDS}


def _calculate_location_score(loc_a: str, loc_b: str) -> int:
    """Memberi skor +30 jika lokasi persis sama, atau +18 jika satu zona berdekatan."""
    if not loc_a or not loc_b:
        return 0
    if loc_a == loc_b:
        return 30

    zone_a = UI_PROXIMITY_ZONES.get(loc_a)
    zone_b = UI_PROXIMITY_ZONES.get(loc_b)
    if zone_a is not None and zone_a == zone_b:
        return 18

    return 0


def find_potential_matches(
    new_item: ItemReport, all_items: list[ItemReport]
) -> list[tuple[ItemReport, int]]:
    """
    Mencari kandidat kecocokan antara laporan LOST dan FOUND menggunakan
    pencocokan kategori, kedekatan zona kampus UI, dan Jaccard Similarity kata kunci.

    Return:
        list[tuple[ItemReport, int]]: Maksimal 5 pasangan (item, skor 0..100)
        terurut dari skor tertinggi dengan skor minimal 35.
    """
    if new_item is None or not all_items:
        return []

    new_type = _get_field(new_item, "report_type")
    if new_type == "LOST":
        target_type = "FOUND"
    elif new_type == "FOUND":
        target_type = "LOST"
    else:
        return []

    new_id = _get_field(new_item, "item_id")
    new_cat = _get_field(new_item, "category")
    new_loc = _get_field(new_item, "location", "")
    new_npm = _get_field(new_item, "ktm_npm")
    words_a = _extract_keywords(
        _get_field(new_item, "title", ""),
        _get_field(new_item, "description", ""),
    )

    matches: list[tuple[ItemReport, int]] = []

    for candidate in all_items:
        cand_id = _get_field(candidate, "item_id")
        if new_id and cand_id and new_id == cand_id:
            continue

        if _get_field(candidate, "report_type") != target_type:
            continue

        if _get_field(candidate, "status") == "RETURNED":
            continue

        cand_cat = _get_field(candidate, "category")

        # Kasus Spesial KTM UI: jika kedua NPM valid & persis sama -> skor 100
        cand_npm = _get_field(candidate, "ktm_npm")
        if (
            new_cat == "KTM UI"
            and cand_cat == "KTM UI"
            and isinstance(new_npm, str)
            and isinstance(cand_npm, str)
            and new_npm.strip()
            and new_npm.strip() == cand_npm.strip()
        ):
            matches.append((candidate, 100))
            continue

        # Wajib kategori sama (40 poin); jika beda, abaikan kandidat
        if new_cat != cand_cat:
            continue

        score = 40.0

        # Tambah skor lokasi (30 poin jika persis, 18 poin jika satu zona)
        cand_loc = _get_field(candidate, "location", "")
        score += _calculate_location_score(new_loc, cand_loc)

        # Tambah skor Jaccard Similarity pada kata kunci (maks 30 poin)
        words_b = _extract_keywords(
            _get_field(candidate, "title", ""),
            _get_field(candidate, "description", ""),
        )
        union_words = words_a | words_b
        if union_words:
            jaccard = len(words_a & words_b) / len(union_words)
            score += jaccard * 30.0

        final_score = min(100, int(round(score)))
        if final_score >= MIN_MATCH_SCORE:
            matches.append((candidate, final_score))

    matches.sort(key=lambda pair: pair[1], reverse=True)
    return matches[:MAX_RESULTS]
