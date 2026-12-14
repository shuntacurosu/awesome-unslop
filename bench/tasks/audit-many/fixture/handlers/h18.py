def handle_18(request):
    """項目 18 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 18, "key": key}
