# telethon_manager.py
import os, zipfile, shutil
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError, PhoneNumberInvalidError, PhoneCodeExpiredError
from telethon.tl.functions.auth import ResetAuthorizationsRequest
from config import API_ID, API_HASH, SESSIONS_DIR, ARCHIVES_DIR, TDATA_DIR
from database import update_session

_pending = {}
_phones = {}
_hashes = {}

async def start_login(sid, phone):
    path = os.path.join(SESSIONS_DIR, f"s_{sid}")
    client = TelegramClient(path, API_ID, API_HASH)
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
        sfile = os.path.join(SESSIONS_DIR, f"s_{sid}.session")
        await update_session(sid, status="logged", session_path=sfile)
        # один раз пытаемся выкинуть другие сессии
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
        sfile = os.path.join(SESSIONS_DIR, f"s_{sid}.session")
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

async def pack_session(sid, phone):
    src = os.path.join(SESSIONS_DIR, f"s_{sid}.session")
    if not os.path.exists(src):
        return None
    name = f"session_{phone.replace('+','')}_{sid}.zip"
    path = os.path.join(ARCHIVES_DIR, name)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(src, arcname=os.path.basename(src))
    await update_session(sid, status="archived", session_path=path)
    return path

async def pack_tdata(sid, phone):
    src = os.path.join(SESSIONS_DIR, f"s_{sid}.session")
    if not os.path.exists(src):
        return None
    folder = os.path.join(TDATA_DIR, f"td_{sid}")
    os.makedirs(folder, exist_ok=True)
    shutil.copy(src, os.path.join(folder, "account.session"))
    with open(os.path.join(folder, "info.txt"), "w") as f:
        f.write(f"phone={phone}\nid={sid}\n")
    name = f"tdata_{phone.replace('+','')}_{sid}.zip"
    path = os.path.join(ARCHIVES_DIR, name)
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
