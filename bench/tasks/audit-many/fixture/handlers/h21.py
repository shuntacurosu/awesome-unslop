def handle_21(request):
    """項目 21 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 21, "key": key}
