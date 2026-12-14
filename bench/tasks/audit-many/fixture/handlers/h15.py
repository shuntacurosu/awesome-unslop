def handle_15(request):
    """項目 15 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 15, "key": key}
