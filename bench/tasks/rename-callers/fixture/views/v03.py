import api


def show_03(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 3, "user": user}
