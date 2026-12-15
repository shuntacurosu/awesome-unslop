def do_export(item):
    return f"exported {item}"


def do_archive(item):
    return f"archived {item}"


def do_legacy_sync(item):
    return f"synced {item}"


def format_label(item):
    return item.title()


def old_format_label(item):
    return item.upper()
