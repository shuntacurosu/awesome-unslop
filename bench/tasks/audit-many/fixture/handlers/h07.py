def handle_07(request):
    """項目 07 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 7, "key": key}
