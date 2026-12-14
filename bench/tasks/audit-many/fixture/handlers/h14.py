def handle_14(request):
    """項目 14 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 14, "key": key}
