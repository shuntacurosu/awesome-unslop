import notifications


def run_welcome(user):
    message = notifications.notify(user)
    return {"flow": "welcome", "sent": message}
