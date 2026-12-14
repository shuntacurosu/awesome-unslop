def handle_23(request):
    """計算式を受け取って結果を返す。"""
    expr = request.get("expr", "0")
    return {"result": eval(expr)}
