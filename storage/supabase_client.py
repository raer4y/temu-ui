import json
import os
import urllib.parse
import urllib.request


def get_supabase_config() -> tuple[str, str] | None:
    """Ambil kredensial Supabase dari st.secrets atau env vars (kecuali mode demo)."""
    try:
        import streamlit as st

        if st.session_state.get("demo_mode"):
            return None
        try:
            url = str(st.secrets.get("SUPABASE_URL", "")).strip()
            key = str(st.secrets.get("SUPABASE_KEY", "")).strip()
            if url and key:
                return url.rstrip("/"), key
        except Exception:
            pass
    except Exception:
        pass

    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_KEY", "").strip()
    if url and key:
        return url.rstrip("/"), key
    return None


def is_supabase_enabled() -> bool:
    return get_supabase_config() is not None


def _headers(key: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    base = {"apikey": key}
    if not key.startswith("sb_"):
        base["Authorization"] = f"Bearer {key}"
    if extra:
        base.update(extra)
    return base


def fetch_table_payloads(table: str) -> list[dict]:
    cfg = get_supabase_config()
    if cfg is None:
        return []
    url, key = cfg
    endpoint = f"{url}/rest/v1/{urllib.parse.quote(table)}?select=data"
    req = urllib.request.Request(
        endpoint,
        headers=_headers(key, {"Accept": "application/json"}),
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        rows = json.loads(resp.read().decode("utf-8"))
    if not isinstance(rows, list):
        return []
    return [row["data"] for row in rows if isinstance(row, dict) and "data" in row]


def sync_table_payloads(table: str, pk_field: str, records: list[dict]) -> None:
    cfg = get_supabase_config()
    if cfg is None:
        return
    url, key = cfg
    table_q = urllib.parse.quote(table)
    pk_q = urllib.parse.quote(pk_field)

    if records:
        body = json.dumps(
            [{pk_field: rec[pk_field], "data": rec} for rec in records],
            ensure_ascii=False,
        ).encode("utf-8")
        req_up = urllib.request.Request(
            f"{url}/rest/v1/{table_q}",
            data=body,
            headers=_headers(
                key,
                {
                    "Content-Type": "application/json",
                    "Prefer": "resolution=merge-duplicates",
                },
            ),
            method="POST",
        )
        with urllib.request.urlopen(req_up, timeout=15):
            pass

    # Hapus baris lama yang sudah tidak ada di daftar records (misal laporan dihapus)
    req_ids = urllib.request.Request(
        f"{url}/rest/v1/{table_q}?select={pk_q}",
        headers=_headers(key, {"Accept": "application/json"}),
        method="GET",
    )
    with urllib.request.urlopen(req_ids, timeout=15) as resp:
        existing_rows = json.loads(resp.read().decode("utf-8"))

    current_pks = {str(rec[pk_field]) for rec in records}
    for row in existing_rows:
        if not isinstance(row, dict) or pk_field not in row:
            continue
        pk_val = str(row[pk_field])
        if pk_val not in current_pks:
            del_url = f"{url}/rest/v1/{table_q}?{pk_q}=eq.{urllib.parse.quote(pk_val)}"
            req_del = urllib.request.Request(
                del_url,
                headers=_headers(key),
                method="DELETE",
            )
            with urllib.request.urlopen(req_del, timeout=15):
                pass


def upload_image_bytes(object_path: str, jpeg_bytes: bytes, bucket: str = "uploads") -> str:
    cfg = get_supabase_config()
    if cfg is None:
        raise RuntimeError("Supabase tidak aktif.")
    url, key = cfg
    clean_obj = object_path.lstrip("/")
    bucket_q = urllib.parse.quote(bucket)
    obj_q = urllib.parse.quote(clean_obj, safe="/")
    endpoint = f"{url}/storage/v1/object/{bucket_q}/{obj_q}"
    req = urllib.request.Request(
        endpoint,
        data=jpeg_bytes,
        headers=_headers(
            key,
            {
                "Content-Type": "image/jpeg",
                "x-upsert": "true",
            },
        ),
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20):
        pass
    return f"{url}/storage/v1/object/public/{bucket_q}/{obj_q}"
