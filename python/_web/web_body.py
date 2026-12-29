# Datei-Version: 1.00 (2026-12-28) - web_body.py
# ----------------------------------------------------------------------------------------------
# Name:           web_body.py
# Path:           _web/web_body.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu (Version 7.06): Inhalt einer Anfrage mit Obergrenze lesen (Issue 434)
# ----------------------------------------------------------------------------------------------
"""Inhalt einer Anfrage lesen, ohne vorher unbegrenzt viel in den Speicher zu laden."""


async def read_limited(request, limit: int):
    """Inhalt der Anfrage, None wenn er größer als limit Bytes ist. Zu große Anfragen werden nicht zu Ende gelesen."""
    try:
        if int(request.headers.get("content-length") or 0) > limit:
            return None
    except ValueError:
        return None
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > limit:
            return None
    return bytes(data)
