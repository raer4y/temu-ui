from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.item import ItemReport


def is_valid_ui_npm(npm: str) -> bool:
    """
    Memvalidasi format NPM mahasiswa Universitas Indonesia.
    Syarat: tepat 10 digit angka dan 2 digit awal di rentang 15..29.
    """
    if not isinstance(npm, str):
        return False

    cleaned = npm.strip()
    if not re.fullmatch(r"\d{10}", cleaned):
        return False

    angkatan_prefix = int(cleaned[:2])
    return 15 <= angkatan_prefix <= 29


def decode_angkatan(npm: str) -> str:
    """
    Membaca tahun angkatan dari 2 digit awal NPM UI.
    Contoh: "2606123456" -> "Angkatan 2026".
    """
    if not isinstance(npm, str):
        return "Tidak Diketahui"

    cleaned = npm.strip()
    if is_valid_ui_npm(cleaned):
        yy = cleaned[:2]
        return f"Angkatan 20{yy}"

    return "Tidak Diketahui"


def mask_npm(npm: str) -> str:
    """
    Menyensor 4 digit terakhir NPM untuk melindungi privasi di halaman publik.
    Contoh: "2606123456" -> "260612****".
    """
    if not isinstance(npm, str):
        return "-"

    cleaned = npm.strip()
    if not cleaned:
        return "-"

    if len(cleaned) >= 10:
        return f"{cleaned[:6]}****"
    if len(cleaned) > 4:
        return f"{cleaned[:-4]}****"
    return "*" * len(cleaned)


def find_ktm_by_npm(target_npm: str, items: list[ItemReport]) -> list[ItemReport]:
    """
    Mencari laporan KTM UI yang masih aktif (OPEN / CLAIM_PENDING) berdasarkan NPM.
    Laporan bertipe FOUND ditempatkan di urutan paling atas.
    """
    if not isinstance(target_npm, str) or not items:
        return []

    cleaned_target = target_npm.strip()
    if not cleaned_target:
        return []

    matched = []
    for item in items:
        category = item.get("category") if isinstance(item, dict) else getattr(item, "category", None)
        ktm_npm = item.get("ktm_npm") if isinstance(item, dict) else getattr(item, "ktm_npm", None)
        status = item.get("status") if isinstance(item, dict) else getattr(item, "status", None)

        if category != "KTM UI":
            continue
        if status not in ("OPEN", "CLAIM_PENDING"):
            continue
        if isinstance(ktm_npm, str) and ktm_npm.strip() == cleaned_target:
            matched.append(item)

    # Utamakan laporan penemuan ("FOUND") di urutan teratas
    def sort_priority(item) -> int:
        report_type = item.get("report_type") if isinstance(item, dict) else getattr(item, "report_type", "")
        return 0 if report_type == "FOUND" else 1

    matched.sort(key=sort_priority)
    return matched
