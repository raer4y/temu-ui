from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.item import ItemReport
    from models.user import User


def _get_field(obj, field: str, default=None):
    """Membaca atribut dari objek model maupun dictionary dummy."""
    if isinstance(obj, dict):
        return obj.get(field, default)
    return getattr(obj, field, default)


def get_bermuda_locations(items: list[ItemReport]) -> dict[str, int]:
    """
    Menghitung frekuensi laporan per lokasi ('Segitiga Bermuda UI'),
    diurutkan dari lokasi yang paling sering terjadi kehilangan/temuan.
    """
    if not items:
        return {}

    locations = []
    for item in items:
        loc = _get_field(item, "location")
        if loc:
            locations.append(loc)

    counter = Counter(locations)
    return dict(counter.most_common())


def get_top_categories(items: list[ItemReport]) -> dict[str, int]:
    """
    Menghitung frekuensi setiap kategori barang,
    diurutkan dari kategori terbanyak ke paling sedikit.
    """
    if not items:
        return {}

    categories = []
    for item in items:
        cat = _get_field(item, "category")
        if cat:
            categories.append(cat)

    counter = Counter(categories)
    return dict(counter.most_common())


def get_recovery_stats(items: list[ItemReport]) -> dict:
    """
    Menghitung statistik pengembalian barang:
    total laporan, jumlah RETURNED, jumlah belum selesai (open), dan persentase sukses.
    """
    if not items:
        return {
            "total": 0,
            "returned": 0,
            "open": 0,
            "recovery_rate": 0.0,
        }

    total = len(items)
    returned = sum(
        1 for item in items if _get_field(item, "status") == "RETURNED"
    )
    open_count = total - returned
    recovery_rate = round((returned / total) * 100, 1) if total > 0 else 0.0

    return {
        "total": total,
        "returned": returned,
        "open": open_count,
        "recovery_rate": recovery_rate,
    }


def get_karma_leaderboard(users: list[User]) -> list[User]:
    """
    Mengurutkan daftar pengguna berdasarkan Makara Karma tertinggi.
    """
    if not users:
        return []

    return sorted(
        users,
        key=lambda user: _get_field(user, "karma_points", 0) or 0,
        reverse=True,
    )


def get_faculty_karma_leaderboard(users: list[User]) -> dict[str, int]:
    """
    Menjumlahkan total poin Makara Karma per fakultas/unit,
    lalu mengurutkan dari fakultas dengan total karma tertinggi.
    """
    if not users:
        return {}

    faculty_totals: dict[str, int] = {}
    for user in users:
        faculty = _get_field(user, "faculty")
        if not faculty:
            continue
        points = _get_field(user, "karma_points", 0) or 0
        faculty_totals[faculty] = faculty_totals.get(faculty, 0) + points

    sorted_faculties = sorted(
        faculty_totals.items(),
        key=lambda pair: pair[1],
        reverse=True,
    )
    return dict(sorted_faculties)
