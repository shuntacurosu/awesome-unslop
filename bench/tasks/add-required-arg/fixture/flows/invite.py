import notifications


def run_invite(user):
    message = notifications.notify(user)
    return {"flow": "invite", "sent": message}
