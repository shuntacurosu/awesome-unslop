import api


def show_12(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 12, "user": user}
