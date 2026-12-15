import notifications


def run_reset(user):
    message = notifications.notify(user)
    return {"flow": "reset", "sent": message}
