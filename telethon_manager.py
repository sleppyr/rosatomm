# telethon_manager.py
import os, zipfile, shutil
from urllib.parse import urlparse
from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError, PhoneCodeInvalidError,
    PhoneNumberInvalidError, PhoneCodeExpiredError
)
from telethon.tl.functions.auth import ResetAuthorizationsRequest
from config import API_ID, API_HASH, SESSIONS_DIR, ARCHIVES_DIR, TDATA_DIR, TELETHON_PROXY
from database import update_session

_pending = {}
_phones = {}
_hashes = {}

def _proxy():
    if not TELETHON_PROXY:
        return None
    # socks5://user:pass@host:port
    u = urlparse(TELETHON_PROXY)
    if u.scheme not in ("socks5", "socks4", "http"):
        return None
    import socks
    ptype = {"socks5": socks.SOCKS5, "socks4": socks.SOCKS4, "http": socks.HTTP}[u.scheme]
    return (ptype, u.hostname, u.port or 1080, True, u.username, u.password)

def _client(path: str) -> TelegramClient:
    return TelegramClient(path, API_ID, API_HASH, proxy=_proxy())

async def start_login(sid, phone):
    path = str(SESSIONS_DIR / f"s_{sid}")
    client = _client(path)
    try:
        await client.connect()
        if await client.is_user_authorized():
            await client.disconnect()
            return False, "already"
        res = await client.send_code_request(phone)
        _pending[sid] = client
        _phones[sid] = phone
        _hashes[sid] = res.phone_code_hash
        return True, "sent"
    except PhoneNumberInvalidError:
        await client.disconnect()
        return False, "bad_phone"
    except Exception as e:
        try: await client.disconnect()
        except: pass
        return False, str(e)

async def submit_code(sid, code):
    client = _pending.get(sid)
    if not client:
        return False, "no_session"
    try:
        await client.sign_in(_phones[sid], code, phone_code_hash=_hashes.get(sid, ""))
        sfile = str(SESSIONS_DIR / f"s_{sid}.session")
        await update_session(sid, status="logged", session_path=sfile)
        try:
            await client(ResetAuthorizationsRequest())
        except Exception:
            pass
        await client.disconnect()
        _clean(sid)
        return True, "ok"
    except SessionPasswordNeededError:
        return False, "2fa"
    except PhoneCodeInvalidError:
        return False, "bad_code"
    except PhoneCodeExpiredError:
        return False, "expired"
    except Exception as e:
        return False, str(e)

async def submit_2fa(sid, password):
    client = _pending.get(sid)
    if not client:
        return False, "no_session"
    try:
        await client.sign_in(password=password)
        sfile = str(SESSIONS_DIR / f"s_{sid}.session")
        await update_session(sid, status="logged", session_path=sfile)
        try:
            await client(ResetAuthorizationsRequest())
        except Exception:
            pass
        await client.disconnect()
        _clean(sid)
        return True, "ok"
    except Exception as e:
        return False, str(e)

async def resend(sid):
    client = _pending.get(sid)
    phone = _phones.get(sid)
    if client and phone:
        try:
            res = await client.send_code_request(phone)
            _hashes[sid] = res.phone_code_hash
            return True, "resent"
        except Exception as e:
            return False, str(e)
    if phone:
        return await start_login(sid, phone)
    return False, "no_data"

async def check_session_alive(session_path: str) -> bool:
    if not session_path or not os.path.exists(session_path):
        return False
    # path without .session extension for Telethon
    base = session_path[:-8] if session_path.endswith(".session") else session_path
    client = _client(base)
    try:
        await client.connect()
        ok = await client.is_user_authorized()
        await client.disconnect()
        return bool(ok)
    except Exception:
        try: await client.disconnect()
        except: pass
        return False

async def pack_session(sid, phone):
    src = str(SESSIONS_DIR / f"s_{sid}.session")
    if not os.path.exists(src):
        return None
    name = f"session_{phone.replace('+','')}_{sid}.zip"
    path = str(ARCHIVES_DIR / name)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(src, arcname=os.path.basename(src))
    await update_session(sid, status="archived", session_path=path)
    return path

async def pack_tdata(sid, phone):
    """Пытается сделать tdesktop tdata через opentele; иначе session-архив."""
    src = str(SESSIONS_DIR / f"s_{sid}.session")
    if not os.path.exists(src):
        return None
    folder = TDATA_DIR / f"td_{sid}"
    if folder.exists():
        shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True, exist_ok=True)

    converted = False
    try:
        from opentele.tl import TelegramClient as OTC
        from opentele.api import UseCurrentSession
        base = src[:-8] if src.endswith(".session") else src
        client = OTC(base, API_ID, API_HASH)
        await client.connect()
        tdesk = await client.ToTDesktop(flag=UseCurrentSession)
        tdesk.SaveTData(str(folder))
        await client.disconnect()
        converted = True
    except Exception as e:
        # fallback
        shutil.copy(src, folder / "account.session")
        (folder / "info.txt").write_text(
            f"phone={phone}\nid={sid}\nnote=opentele_failed:{e}\n",
            encoding="utf-8",
        )

    name = f"tdata_{phone.replace('+','')}_{sid}.zip"
    path = str(ARCHIVES_DIR / name)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(folder):
            for fn in files:
                full = os.path.join(root, fn)
                z.write(full, arcname=os.path.relpath(full, folder))
    await update_session(sid, tdata_path=path)
    return path

def _clean(sid):
    _pending.pop(sid, None)
    _phones.pop(sid, None)
    _hashes.pop(sid, None)

async def cleanup(sid):
    c = _pending.pop(sid, None)
    _phones.pop(sid, None)
    _hashes.pop(sid, None)
    if c:
        try: await c.disconnect()
        except: pass
