import api


def show_05(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 5, "user": user}
