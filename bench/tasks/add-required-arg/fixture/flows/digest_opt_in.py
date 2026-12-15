import notifications


def run_digest_opt_in(user):
    message = notifications.notify(user)
    return {"flow": "digest_opt_in", "sent": message}
