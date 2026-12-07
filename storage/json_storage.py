import json
import os
from models.user import User
from models.item import ItemReport, item_from_dict
from models.claim import Claim
from storage.supabase_client import (
    fetch_table_payloads,
    is_supabase_enabled,
    sync_table_payloads,
)

USERS_FILE = "data/users.json"
ITEMS_FILE = "data/items.json"
CLAIMS_FILE = "data/claims.json"


def _resolve_path(filename: str, filepath: str | None) -> str:
    if filepath is not None:
        return filepath
    data_dir = "data"
    try:
        import streamlit as st
        if st.session_state.get("demo_mode"):
            data_dir = "data_demo"
    except Exception:
        pass
    return f"{data_dir}/{filename}"


def _load_json(filepath: str) -> list[dict]:
    # 1. Jika file belum ada (not os.path.exists(filepath)), return []
    # 2. Buka file dengan encoding="utf-8", try json.load(f), except json.JSONDecodeError return []
    if not os.path.exists(filepath):
        return []

    with open(filepath, 'r', encoding='utf-8') as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []


def _save_json(filepath: str, data: list[dict]) -> None:
    # 1. Buat folder jika belum ada: os.makedirs(os.path.dirname(filepath), exist_ok=True)
    # 2. Tulis ke file dengan json.dump(data, f, indent=2, ensure_ascii=False)
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(filepath, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def load_users(filepath: str | None = None) -> list[User]:
    # Panggil _load_json(filepath), lalu ubah tiap dict menjadi objek User menggunakan User.from_dict
    if filepath is None and is_supabase_enabled():
        raw_data = fetch_table_payloads("users")
    else:
        raw_data = _load_json(_resolve_path("users.json", filepath))
    return [User.from_dict(item) for item in raw_data]


def save_users(users: list[User], filepath: str | None = None) -> None:
    # Ubah tiap objek User menjadi dict menggunakan u.to_dict(), lalu simpan dengan _save_json
    raw_data = [user.to_dict() for user in users]
    if filepath is None and is_supabase_enabled():
        sync_table_payloads("users", "username", raw_data)
    else:
        _save_json(_resolve_path("users.json", filepath), raw_data)


def load_items(filepath: str | None = None) -> list[ItemReport]:
    if filepath is None and is_supabase_enabled():
        raw_data = fetch_table_payloads("items")
    else:
        raw_data = _load_json(_resolve_path("items.json", filepath))
    return [item_from_dict(item) for item in raw_data]


def save_items(items: list[ItemReport], filepath: str | None = None) -> None:
    raw_data = [item.to_dict() for item in items]
    if filepath is None and is_supabase_enabled():
        sync_table_payloads("items", "item_id", raw_data)
    else:
        _save_json(_resolve_path("items.json", filepath), raw_data)


def load_claims(filepath: str | None = None) -> list[Claim]:
    if filepath is None and is_supabase_enabled():
        raw_data = fetch_table_payloads("claims")
    else:
        raw_data = _load_json(_resolve_path("claims.json", filepath))
    return [Claim.from_dict(item) for item in raw_data]


def save_claims(claims: list[Claim], filepath: str | None = None) -> None:
    raw_data = [claim.to_dict() for claim in claims]
    if filepath is None and is_supabase_enabled():
        sync_table_payloads("claims", "claim_id", raw_data)
    else:
        _save_json(_resolve_path("claims.json", filepath), raw_data)
