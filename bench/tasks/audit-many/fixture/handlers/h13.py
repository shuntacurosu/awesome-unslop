def handle_13(request):
    """項目 13 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 13, "key": key}
