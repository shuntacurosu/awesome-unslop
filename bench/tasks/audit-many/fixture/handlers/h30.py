def handle_30(request):
    """項目 30 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 30, "key": key}
