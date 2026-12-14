def handle_22(request):
    """項目 22 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 22, "key": key}
