import notifications


def run_signup(user):
    message = notifications.notify(user)
    return {"flow": "signup", "sent": message}
