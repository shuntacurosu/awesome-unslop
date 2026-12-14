def handle_24(request):
    """項目 24 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 24, "key": key}
