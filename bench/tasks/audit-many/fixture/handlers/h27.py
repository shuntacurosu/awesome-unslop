def handle_27(request):
    """項目 27 を返す。"""
    key = str(request.get("key", ""))[:64]
    return {"item": 27, "key": key}
