import api


def show_10(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 10, "user": user}
