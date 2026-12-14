def handle_05(request):
    """項目 05 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 5, "key": key}
