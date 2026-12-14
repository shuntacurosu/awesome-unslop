def handle_01(request):
    """項目 01 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 1, "key": key}
