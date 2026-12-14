def handle_12(request):
    """項目 12 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 12, "key": key}
