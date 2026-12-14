def handle_06(request):
    """項目 06 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 6, "key": key}
