"""Küçük yardımcı komutlar.

Kullanım:
    uv run python -m app.cli hash-password
    uv run python -m app.cli secret
"""

import getpass
import secrets
import sys

from app.common.security import hash_password


def _hash_password_cmd() -> None:
    """Parolayı sorar ve .env'e yapıştırılacak hash'i basar.

    getpass kullanıyoruz: parola yazarken ekranda GÖRÜNMEZ ve kabuk
    geçmişine (history) kaydolmaz. `input()` kullansaydık parola
    terminalin geçmişinde kalırdı.
    """
    parola = getpass.getpass("Yeni admin parolasi: ")
    if not parola:
        print("Parola bos olamaz.", file=sys.stderr)
        raise SystemExit(1)

    if parola != getpass.getpass("Tekrar: "):
        print("Parolalar eslesmiyor.", file=sys.stderr)
        raise SystemExit(1)

    if len(parola) < 12:
        print("UYARI: 12 karakterden kisa parola onerilmez.", file=sys.stderr)

    print("\n.env dosyasina ekle:\n")
    print(f"ADMIN_PASSWORD_HASH={hash_password(parola)}")


def _secret_cmd() -> None:
    """JWT imzalama anahtarı üretir."""
    print("\n.env dosyasina ekle:\n")
    print(f"JWT_SECRET={secrets.token_urlsafe(32)}")


COMMANDS = {
    "hash-password": _hash_password_cmd,
    "secret": _secret_cmd,
}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(f"Kullanim: python -m app.cli [{' | '.join(COMMANDS)}]", file=sys.stderr)
        raise SystemExit(1)
    COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    main()
