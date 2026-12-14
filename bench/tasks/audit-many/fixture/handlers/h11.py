def handle_11(request):
    """項目 11 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 11, "key": key}
