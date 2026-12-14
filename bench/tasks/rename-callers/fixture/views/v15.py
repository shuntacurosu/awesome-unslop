import api


def show_15(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 15, "user": user}
