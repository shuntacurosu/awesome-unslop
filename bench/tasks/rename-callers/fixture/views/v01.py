import api


def show_01(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 1, "user": user}
