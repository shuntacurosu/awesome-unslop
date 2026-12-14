def handle_04(request):
    """項目 04 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 4, "key": key}
