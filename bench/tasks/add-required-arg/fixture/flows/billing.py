import notifications


def run_billing(user):
    message = notifications.notify(user)
    return {"flow": "billing", "sent": message}
