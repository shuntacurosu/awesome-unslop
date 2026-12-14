import api


def show_14(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 14, "user": user}
