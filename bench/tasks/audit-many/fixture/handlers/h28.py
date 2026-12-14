def handle_28(request):
    """項目 28 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 28, "key": key}
