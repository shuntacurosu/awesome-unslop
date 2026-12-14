def handle_29(request):
    """項目 29 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 29, "key": key}
