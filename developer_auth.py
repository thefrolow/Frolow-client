"""Offline, machine-bound developer entitlement verification.

Only the public half of the signing key ships with the client. A local token
cannot grant access on a different Windows installation without a new signature.
"""

import base64
import hashlib
import json
import os
import uuid
from pathlib import Path

PUBLIC_N = int("9900e8b03c81f6ff40cf80f35db5927dd143e1980bc97f9255b56d7865fa8c843e1e592eb44ef2bb7a5b83338c5a3f8bdf591f8907b974b180f14815fc154dbc957173449172dff68246896e9098d6f6bc08ed8a835f506103c29b4734fc96d8def99124ca7d7bb696b1f211a44e8a7898d8825a69ec7f45738ecd2c2b68584eb1996f9444ad3b76640b274ab1df125dce6de43780769264bee0ddff618c744d07425bffa78ef947f6b7c53181652283331318af71adcca842a1958249278428cc80f9f106b9fa50a994d93d49588c8c09865e645fe5179e75c8365b4491a0a41044774484c4b44d711c3a69b8a87298b018d80a30cf3e6cf3e2f4d8365ff587", 16)
PUBLIC_E = 65537
TOKEN_PATH = Path(os.getenv("APPDATA", str(Path.home()))) / "FrolowClient" / "developer-license.json"
SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def machine_fingerprint():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
            machine_guid = str(winreg.QueryValueEx(key, "MachineGuid")[0])
    except (ImportError, OSError):
        machine_guid = str(uuid.getnode())
    return hashlib.sha256(("FrolowClient developer v1:" + machine_guid).encode()).hexdigest()


def payload_bytes(payload):
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def verify_token(token, fingerprint=None):
    try:
        if not isinstance(token, dict) or set(token) != {"payload", "signature"}:
            return False
        payload = token["payload"]
        if not isinstance(payload, dict) or payload.get("scope") != "developer-v1":
            return False
        if payload.get("machine") != (fingerprint or machine_fingerprint()):
            return False
        signature = base64.b64decode(token["signature"], validate=True)
        size = (PUBLIC_N.bit_length() + 7) // 8
        if len(signature) != size:
            return False
        digest_info = SHA256_PREFIX + hashlib.sha256(payload_bytes(payload)).digest()
        expected = b"\x00\x01" + b"\xff" * (size - len(digest_info) - 3) + b"\x00" + digest_info
        actual = pow(int.from_bytes(signature, "big"), PUBLIC_E, PUBLIC_N).to_bytes(size, "big")
        return actual == expected
    except (TypeError, ValueError, UnicodeError, OverflowError):
        return False


def developer_enabled():
    try:
        if TOKEN_PATH.stat().st_size > 8192:
            return False
        return verify_token(json.loads(TOKEN_PATH.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return False
