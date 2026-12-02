try:
    await wait.delete()
except Exception:
    pass
await m.answer(text, parse_mode="HTML", reply_markup=code_kb(""))
