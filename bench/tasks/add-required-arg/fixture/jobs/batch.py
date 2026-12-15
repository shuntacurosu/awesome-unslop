import notifications


def send_all(users):
    """毎晩、全員に送る。"""
    return list(map(notifications.notify, users))
