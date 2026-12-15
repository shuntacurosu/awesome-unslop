def button(label, variant="primary"):
    """variant は "primary"、"secondary"、"danger" のどれか。"""
    return f'<button class="btn-{variant}">{label}</button>'


def toolbar():
    return button("Save") + button("Delete", "danger")
