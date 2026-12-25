# -*- coding: utf-8 -*-
"""
S9X FF Guest Account Generator — External API wrapper
API: https://s9x-ff-guist-genaretor-v5-api.vercel.app/gen
Dev: SABBIR (@S9X_SABBIR)
"""
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional
import httpx

API_URL = "https://s9x-ff-guist-genaretor-v5-api.vercel.app/gen"
DEFAULT_PREFIX = "SABBIR"

REGION_MAP = {
    "BD": "BD", "IND": "IND", "PK": "PK", "SG": "SG", "ID": "ID",
    "ME": "ME", "TH": "TH", "EU": "EU", "US": "US", "SAC": "SAC",
    "LK": "LK", "VN": "VN", "BR": "BR", "NA": "NA", "CIS": "CIS",
}


def canonical_region(region: str) -> str:
    r = str(region or "BD").strip().upper()
    return REGION_MAP.get(r, "BD")


def _extract_account(data, region: str, prefix: str) -> Optional[dict]:
    if not data:
        return None
    # Unwrap nested containers
    for _ in range(4):
        if not isinstance(data, dict):
            break
        moved = False
        for key in ("data", "result", "account", "user", "response",
                    "accounts", "result_data", "payload"):
            val = data.get(key)
            if val:
                if isinstance(val, list) and val:
                    data = val[0]
                    moved = True
                    break
                if isinstance(val, dict):
                    data = val
                    moved = True
                    break
        if not moved:
            break

    if not isinstance(data, dict):
        return None

    uid = None
    for k in ("uid", "account_id", "id", "user_id", "guest_uid",
              "userId", "accountId", "guestUid", "uid_account"):
        v = data.get(k)
        if v:
            uid = str(v)
            break
    if not uid:
        return None

    pwd = None
    for k in ("password", "pass", "pwd", "passwd", "pass_word", "passWord", "passcode"):
        v = data.get(k)
        if v:
            pwd = str(v)
            break
    if not pwd:
        return None

    name = None
    for k in ("name", "nickname", "username", "nick", "nickName", "nick_name", "display_name"):
        v = data.get(k)
        if v:
            name = str(v)
            break
    if not name:
        suffix = uid[-4:] if len(uid) >= 4 else uid
        name = f"{prefix}_{suffix}"

    token = ""
    for k in ("token", "jwt_token", "jwt", "access_token", "accessToken", "jwtToken"):
        v = data.get(k)
        if v:
            token = str(v)
            break

    return {
        "uid": uid,
        "password": pwd,
        "name": name,
        "nickname": name,
        "account_id": uid,
        "jwt_token": token,
        "access_token": token,
        "region": region,
        "server_url": str(data.get("server_url") or ""),
        "functional_addrs": str(data.get("functional_addrs") or ""),
        "informational_addrs": str(data.get("informational_addrs") or ""),
        "server_time": int(data.get("server_time") or time.time()),
        "aes_ak": str(data.get("aes_ak") or ""),
        "iv_i": str(data.get("iv_i") or ""),
        "level": int(data.get("level") or 2),
        "exp": int(data.get("exp") or 48),
        "clan_joined": False,
        "clan_join_msg": "",
        "release_version": "OB56",
        "client_version": str(data.get("client_version") or "1.135.3"),
        "client_version_code": str(data.get("client_version_code") or "2019121489"),
    }


class AccountGenerator:
    """Fetches guest accounts from S9X external API (SABBIR)."""

    @staticmethod
    def generate_one(region: str = "BD", prefix: str = DEFAULT_PREFIX) -> Optional[dict]:
        reg = canonical_region(region)
        pfx = prefix or DEFAULT_PREFIX
        try:
            with httpx.Client(timeout=25.0, verify=False) as c:
                r = c.get(API_URL, params={"region": reg, "count": 1, "prefix": pfx})
            if r.status_code != 200:
                return None
            try:
                data = r.json()
            except Exception:
                return None
            return _extract_account(data, reg, pfx)
        except Exception:
            return None

    @staticmethod
    def generate_batch(count: int = 4, region: str = "BD", prefix: str = DEFAULT_PREFIX,
                       active_mode: bool = True, callback=None) -> List[dict]:
        reg = canonical_region(region)
        pfx = prefix or DEFAULT_PREFIX
        count = max(1, int(count))

        def _prog(msg: str):
            if callback:
                try:
                    callback(msg)
                except Exception:
                    pass

        def _gen_one(idx: int) -> Optional[dict]:
            _prog(f"[S9X API] Requesting account {idx + 1}/{count} (region={reg})...")
            acc = AccountGenerator.generate_one(reg, pfx)
            if not acc:
                _prog(f"[S9X API] Retry {idx + 1}/{count}...")
                time.sleep(0.7)
                acc = AccountGenerator.generate_one(reg, pfx)
            if acc:
                _prog(f"[S9X API] OK {idx + 1}/{count} · UID={acc['uid']} · Nick={acc['name']}")
            else:
                _prog(f"[S9X API] FAIL {idx + 1}/{count}")
            return acc

        accounts: List[dict] = []
        try:
            with ThreadPoolExecutor(max_workers=min(4, count)) as ex:
                futures = [ex.submit(_gen_one, i) for i in range(count)]
                for f in futures:
                    try:
                        acc = f.result(timeout=60)
                    except Exception:
                        acc = None
                    if acc:
                        accounts.append(acc)
        except Exception:
            # Fallback: sequential
            for i in range(count):
                acc = _gen_one(i)
                if acc:
                    accounts.append(acc)
        return accounts