def handle_03(request):
    """項目 03 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 3, "key": key}
