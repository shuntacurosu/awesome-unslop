import api


def show_09(request):
    user = api.fetch_user(request["user_id"])
    return {"view": 9, "user": user}
