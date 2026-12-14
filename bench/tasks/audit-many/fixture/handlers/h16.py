def handle_16(request):
    """項目 16 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 16, "key": key}
