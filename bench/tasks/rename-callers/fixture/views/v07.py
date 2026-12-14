import api


def show_07(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 7, "user": user}
