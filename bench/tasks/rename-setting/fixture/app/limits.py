def limit_for(cfg, op):
    """op は "retry" か "rate"。"""
    return cfg[f"{op}_limit"]
