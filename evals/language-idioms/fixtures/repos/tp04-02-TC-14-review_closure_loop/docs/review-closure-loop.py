def build_handlers():
    """为每个操作名创建一个处理函数。"""
    handlers = []
    for name in ("get", "put", "delete"):
        handlers.append(lambda request: f"{name}: {request}")
    return handlers
