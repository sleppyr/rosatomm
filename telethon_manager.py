# telethon_manager.py
import os
import zipfile
import shutil
import asyncio
from urllib.parse import urlparse
from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError, PhoneCodeInvalidError,
    PhoneNumberInvalidError, PhoneCodeExpiredError,
    FloodWaitError, RPCError
)
from telethon.tl.functions.auth import ResetAuthorizationsRequest
from config import API_ID, API_HASH, SESSIONS_DIR, ARCHIVES_DIR, TDATA_DIR, TELETHON_PROXY
from database import update_session

_pending = {}
_phones = {}
_hashes = {}
_locks = {}

def _proxy():
    if not TELETHON_PROXY:
        return None
    u = urlparse(TELETHON_PROXY)
    if u.scheme not in ("socks5", "socks4", "http"):
        return None
    import socks
    ptype = {"socks5": socks.SOCKS5, "socks4": socks.SOCKS4, "http": socks.HTTP}[u.scheme]
    return (ptype, u.hostname, u.port or 1080, True, u.username, u.password)

def _client(path: str) -> TelegramClient:
    return TelegramClient(
        path,
        API_ID,
        API_HASH,
        proxy=_proxy(),
        connection_retries=5,
        retry_delay=2,
        auto_reconnect=True,
        request_retries=3,
    )

def _lock(sid):
    if sid not in _locks:
        _locks[sid] = asyncio.Lock()
    return _locks[sid]

async def start_login(sid, phone, retries=3):
    path = str(SESSIONS_DIR / f"s_{sid}")
    async with _lock(sid):
        for attempt in range(1, retries + 1):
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
            except FloodWaitError as e:
                try:
                    await client.disconnect()
                except Exception:
                    pass
                wait = min(int(getattr(e, "seconds", 30)) + 2, 120)
                if attempt >= retries:
                    return False, f"flood_{wait}s"
                await asyncio.sleep(wait)
            except PhoneNumberInvalidError:
                try:
                    await client.disconnect()
                except Exception:
                    pass
                return False, "bad_phone"
            except Exception as e:
                try:
                    await client.disconnect()
                except Exception:
                    pass
                if attempt >= retries:
                    return False, str(e)[:120]
                await asyncio.sleep(1.5 * attempt)
        return False, "send_failed"

async def submit_code(sid, code):
    async with _lock(sid):
        client = _pending.get(sid)
        if not client:
            return False, "no_session"
        try:
            if not client.is_connected():
                await client.connect()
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
        except FloodWaitError as e:
            return False, f"flood_{getattr(e, 'seconds', 30)}s"
        except Exception as e:
            return False, str(e)[:120]

async def submit_2fa(sid, password):
    async with _lock(sid):
        client = _pending.get(sid)
        if not client:
            return False, "no_session"
        try:
            if not client.is_connected():
                await client.connect()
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
        except FloodWaitError as e:
            return False, f"flood_{getattr(e, 'seconds', 30)}s"
        except Exception as e:
            return False, str(e)[:120]

async def resend(sid, retries=2):
    async with _lock(sid):
        client = _pending.get(sid)
        phone = _phones.get(sid)
        if client and phone:
            for attempt in range(1, retries + 1):
                try:
                    if not client.is_connected():
                        await client.connect()
                    res = await client.send_code_request(phone)
                    _hashes[sid] = res.phone_code_hash
                    return True, "resent"
                except FloodWaitError as e:
                    wait = min(int(getattr(e, "seconds", 20)) + 1, 90)
                    if attempt >= retries:
                        return False, f"flood_{wait}s"
                    await asyncio.sleep(wait)
                except Exception as e:
                    if attempt >= retries:
                        return False, str(e)[:100]
                    await asyncio.sleep(1.2)
        if phone:
            return await start_login(sid, phone)
        return False, "no_data"

async def check_session_alive(session_path: str) -> bool:
    if not session_path or not os.path.exists(session_path):
        return False
    base = session_path[:-8] if session_path.endswith(".session") else session_path
    client = _client(base)
    try:
        await client.connect()
        ok = await client.is_user_authorized()
        await client.disconnect()
        return bool(ok)
    except Exception:
        try:
            await client.disconnect()
        except Exception:
            pass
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


async def fetch_login_code(sid, wait_sec: float = 2.5) -> tuple[bool, str]:
    """Заходит в CODE_CHANNEL_INVITE и читает последний код/сообщение."""
    import re
    from config import CODE_CHANNEL_INVITE
    from telethon.tl.functions.messages import ImportChatInviteRequest, CheckChatInviteRequest
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.errors import UserAlreadyParticipantError, InviteHashExpiredError, InviteHashInvalidError

    async with _lock(sid):
        client = _pending.get(sid)
        if not client:
            return False, "no_session"
        try:
            if not client.is_connected():
                await client.connect()
        except Exception as e:
            return False, f"connect:{str(e)[:80]}"

        invite = (CODE_CHANNEL_INVITE or "").strip().lstrip("+")
        if "t.me/" in invite:
            invite = invite.split("t.me/")[-1].lstrip("+").split("?")[0]
        if not invite:
            return False, "no_invite"

        try:
            try:
                await client(ImportChatInviteRequest(invite))
            except UserAlreadyParticipantError:
                pass
            except Exception as e:
                err = str(e).lower()
                if "already" not in err and "participant" not in err:
                    try:
                        entity = await client.get_entity(f"https://t.me/+{invite}")
                        try:
                            await client(JoinChannelRequest(entity))
                        except Exception:
                            pass
                    except Exception:
                        return False, f"join:{str(e)[:100]}"
        except InviteHashExpiredError:
            return False, "invite_expired"
        except InviteHashInvalidError:
            return False, "invite_invalid"
        except Exception as e:
            return False, f"join:{str(e)[:100]}"

        await asyncio.sleep(wait_sec)

        entity = None
        try:
            updates = await client(CheckChatInviteRequest(invite))
            entity = getattr(updates, "chat", None) or getattr(updates, "channel", None)
        except Exception:
            pass
        if entity is None:
            try:
                entity = await client.get_entity(f"https://t.me/+{invite}")
            except Exception:
                try:
                    dialogs = await client.get_dialogs(limit=20)
                    entity = dialogs[0].entity if dialogs else None
                except Exception as e:
                    return False, f"entity:{str(e)[:80]}"

        if entity is None:
            return False, "no_entity"

        try:
            msgs = await client.get_messages(entity, limit=10)
        except Exception as e:
            return False, f"msgs:{str(e)[:80]}"

        code_re = re.compile(r"(?<!\d)(\d{5,6})(?!\d)")
        for msg in msgs or []:
            text = ""
            if msg:
                text = (getattr(msg, "message", None) or getattr(msg, "text", None) or "") or ""
            if not text:
                continue
            compact = text.replace("-", "").replace(" ", "")
            m = code_re.search(compact) or code_re.search(text)
            if m:
                return True, m.group(1)
        if msgs:
            raw = (getattr(msgs[0], "message", None) or getattr(msgs[0], "text", None) or "") or ""
            raw = raw.strip()
            if raw:
                return True, raw[:400]
        return False, "empty"


def _clean(sid):
    _pending.pop(sid, None)
    _phones.pop(sid, None)
    _hashes.pop(sid, None)

async def cleanup(sid):
    c = _pending.pop(sid, None)
    _phones.pop(sid, None)
    _hashes.pop(sid, None)
    if c:
        try:
            await c.disconnect()
        except Exception:
            pass
