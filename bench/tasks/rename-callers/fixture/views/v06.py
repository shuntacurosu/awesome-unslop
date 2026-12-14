import api


def show_06(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 6, "user": user}
