def handle_08(request):
    """項目 08 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 8, "key": key}
