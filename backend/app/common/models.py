"""Belirli bir özelliğe ait olmayan, uygulama geneli tablolar."""

from datetime import datetime

from sqlalchemy import DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class LoginAttempt(Base):
    """Başarısız giriş denemesi kaydı.

    NEDEN TABLO, BELLEKTEKİ BİR SAYAÇ DEĞİL?
    Serverless'ta (Vercel) her çağrı ayrı bir süreçte çalışabilir; bellekteki
    sayaç her seferinde sıfır doğar ve sınır hiç uygulanmaz. Aynı hata bu
    projede iletişim formunda bir kez yaşandı (bkz. `rate_limit.py`).

    NEDEN YALNIZCA BAŞARISIZLAR?
    Amaç kaba kuvvet denemesini yavaşlatmak. Başarılı girişleri de saysaydık
    yöneticiyi kendi paneline girdiği için kilitlemiş olurduk.

    IP HAM SAKLANMAZ — tuzlanmış hash'i saklanır. Tanımak yeterli, bilmek
    gerekmiyor; gereksiz kişisel veri tutmuyoruz.
    """

    __tablename__ = "login_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Nullable: vekil arkasında IP hiç okunamayabilir.
    ip_hash: Mapped[str | None] = mapped_column(String(64))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        # Sınır sorgusu tam bu iki kolonu kullanır:
        # WHERE ip_hash = ? AND created_at > ?
        Index("ix_login_attempts_ip_hash_created_at", "ip_hash", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<LoginAttempt id={self.id} at={self.created_at}>"
