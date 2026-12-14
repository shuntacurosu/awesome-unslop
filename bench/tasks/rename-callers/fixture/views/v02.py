import api


def show_02(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 2, "user": user}
