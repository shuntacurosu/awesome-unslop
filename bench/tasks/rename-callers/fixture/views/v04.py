import api


def show_04(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 4, "user": user}
