def drain(queue):
    """按顺序处理队列里的所有待办项。"""
    while queue:
        item = queue.pop(0)
        process(item)
