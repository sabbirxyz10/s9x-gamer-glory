def _extract_account(data, region: str, prefix: str) -> Optional[dict]:
    if not data:
        return None
    obj = data
    # Recursively unwrap lists and dict wrappers
    for _ in range(6):
        if isinstance(obj, list):
            if len(obj) == 0:
                return None
            obj = obj[0]
            continue
        if isinstance(obj, dict):
            moved = False
            for key in ("data", "result", "account", "user", "response",
                        "accounts", "result_data", "payload", "items", "list",
                        "account_list", "results"):
                val = obj.get(key)
                if val and isinstance(val, (dict, list)):
                    obj = val
                    moved = True
                    break
            if moved:
                continue
            break
        return None

    if not isinstance(obj, dict):
        return None

    uid = None
    for k in ("uid", "account_id", "id", "user_id", "guest_uid",
              "userId", "accountId", "guestUid", "uid_account", "Uid", "UID"):
        v = obj.get(k)
        if v:
            uid = str(v)
            break
    if not uid:
        return None

    pwd = None
    for k in ("password", "pass", "pwd", "passwd", "pass_word", "passWord", "passcode"):
        v = obj.get(k)
        if v:
            pwd = str(v)
            break
    if not pwd:
        return None

    name = None
    for k in ("name", "nickname", "username", "nick", "nickName",
              "nick_name", "display_name", "Account_name"):
        v = obj.get(k)
        if v:
            name = str(v)
            break
    if not name:
        suffix = uid[-4:] if len(uid) >= 4 else uid
        name = f"{prefix}_{suffix}"

    token = ""
    for k in ("token", "jwt_token", "jwt", "access_token", "accessToken", "jwtToken"):
        v = obj.get(k)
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
        "server_url": str(obj.get("server_url") or ""),
        "functional_addrs": str(obj.get("functional_addrs") or ""),
        "informational_addrs": str(obj.get("informational_addrs") or ""),
        "server_time": int(obj.get("server_time") or time.time()),
        "aes_ak": str(obj.get("aes_ak") or ""),
        "iv_i": str(obj.get("iv_i") or ""),
        "level": int(obj.get("level") or 2),
        "exp": int(obj.get("exp") or 48),
        "clan_joined": False,
        "clan_join_msg": "",
        "release_version": "OB56",
        "client_version": str(obj.get("client_version") or "1.135.3"),
        "client_version_code": str(obj.get("client_version_code") or "2019121489"),
    }
