import api


def show_11(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 11, "user": user}
