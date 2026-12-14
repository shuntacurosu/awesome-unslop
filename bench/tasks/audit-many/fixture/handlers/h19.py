def handle_19(request):
    """項目 19 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 19, "key": key}
