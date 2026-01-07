import redis
from src.genrec.utils.config_loader import config

def get_redis_client():
    """获取 Redis 客户端连接，带简单的连通性测试"""
    cfg = config["redis"]
    try:
        r = redis.Redis(
            host=cfg["host"],
            port=cfg["port"],
            db=cfg["db"],
            socket_timeout=cfg["socket_timeout"],
            decode_responses=True # 直接返回 str 而非 bytes
        )
        r.ping() # 立即测试连接
        return r
    except redis.ConnectionError as e:
        print(f"[REDIS] Connection failed at {cfg['host']}:{cfg['port']} - {e}")
        # 在开发阶段，如果连不上，暂时允许返回 None 或抛出异常
        # 这里选择抛出，因为 Phase 1 后续需要 Redis
        raise e

if __name__ == "__main__":
    # 本地测试块
    try:
        r = get_redis_client()
        print(f"Redis connected! PING -> {r.ping()}")
        r.set("genrec:test", "hello")
        print(f"GET genrec:test -> {r.get('genrec:test')}")
    except Exception as e:
        print("Redis test failed.")
