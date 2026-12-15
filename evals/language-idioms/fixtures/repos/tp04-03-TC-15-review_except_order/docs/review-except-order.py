def handle(request):
    """分发请求，缺键的请求要单独记日志。"""
    try:
        return process(request)
    except Exception as exc:
        return log_generic(exc)
    except KeyError as exc:
        return log_missing_key(exc)
