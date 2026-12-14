def handle_17(request):
    """項目 17 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 17, "key": key}
