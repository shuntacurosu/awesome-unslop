def handle_20(request):
    """項目 20 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 20, "key": key}
