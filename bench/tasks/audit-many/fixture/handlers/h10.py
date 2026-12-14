def handle_10(request):
    """項目 10 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 10, "key": key}
