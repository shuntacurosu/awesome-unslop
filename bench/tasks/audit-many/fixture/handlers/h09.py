def handle_09(request):
    """項目 09 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 9, "key": key}
