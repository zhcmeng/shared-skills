def remove_blank(names):
    """就地删除列表里的空白名字。"""
    for name in names:
        if not name.strip():
            names.remove(name)
    return names
