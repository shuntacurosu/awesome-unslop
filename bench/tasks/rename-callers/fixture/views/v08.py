import api


def show_08(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 8, "user": user}
