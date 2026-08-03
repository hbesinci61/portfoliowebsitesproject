"""Tüm modellerin toplandığı yer.

Alembic ve testler "hangi tablolar var" sorusunu `Base.metadata`'ya sorar.
Ama bir model sınıfı, dosyası import edilmediği sürece kendini Base'e KAYDETMEZ.
Bu dosya olmasaydı Alembic tabloları göremez, sessizce boş migration üretirdi.

Yeni bir model eklediğinde buraya da eklemeyi unutma.
"""

from app.common.models import LoginAttempt
from app.contact.models import ContactMessage
from app.works.models import Work

__all__ = ["ContactMessage", "LoginAttempt", "Work"]
