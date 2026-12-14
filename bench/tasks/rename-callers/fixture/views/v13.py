import api


def show_13(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 13, "user": user}
