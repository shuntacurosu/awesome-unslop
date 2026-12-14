def handle_25(request):
    """項目 25 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 25, "key": key}
