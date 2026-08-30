"""هش و راستی‌آزمایی رمز عبور — pbkdf2_hmac از کتابخانه استاندارد (بدون وابستگی اضافه)."""
from __future__ import annotations

import hashlib
import hmac
import os

ALGO = "sha256"
ITERATIONS = 200_000


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac(ALGO, password.encode("utf-8"), bytes.fromhex(salt), ITERATIONS)
    return f"pbkdf2_{ALGO}${ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iterations, salt, expected = stored.split("$")
        dk = hashlib.pbkdf2_hmac(ALGO, password.encode("utf-8"), bytes.fromhex(salt), int(iterations))
        return hmac.compare_digest(dk.hex(), expected)
    except (ValueError, AttributeError):
        # سازگاری با رمزهای قدیمی متن‌ساده (فقط برای مهاجرت؛ در ثبت‌نام هرگز استفاده نمی‌شود)
        return hmac.compare_digest(password, stored or "")
