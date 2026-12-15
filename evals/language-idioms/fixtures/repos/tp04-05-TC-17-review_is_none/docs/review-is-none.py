def resolve_ttl(config):
    """ttl 没设置时用默认值 300；ttl: 0 表示关闭缓存。"""
    ttl = config.get("ttl")
    if not ttl:
        return 300
    return ttl
