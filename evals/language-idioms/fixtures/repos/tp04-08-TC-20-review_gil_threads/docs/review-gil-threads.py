from concurrent.futures import ThreadPoolExecutor


def heavy_compute(job):
    """CPU 密集的累加计算。"""
    total = 0
    for i in range(job):
        total += i
    return total


def run_jobs(jobs):
    """并行计算一批 CPU 密集任务。"""
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(heavy_compute, jobs))
