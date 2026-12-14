def handle_26(request):
    """項目 26 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 26, "key": key}
