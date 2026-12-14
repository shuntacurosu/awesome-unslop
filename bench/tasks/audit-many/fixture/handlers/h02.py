def handle_02(request):
    """項目 02 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 2, "key": key}
