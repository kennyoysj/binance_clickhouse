import asyncio
from threading import Lock
from typing import Dict

from pyrate_limiter import Rate, Limiter, BucketFullException


class TokenBucketServer:
    bucket_map: Dict[str, Limiter]

    def __init__(self):
        self.bucket_map = {}
        self.lock = Lock()

    def get_bucket(self, key, max_requests, window_seconds) -> Limiter:
        """
            获取令牌桶，如果没有就按照传入的参数创建令牌桶并返回，如果有则直接返回
        """
        if key in self.bucket_map:
            return self.bucket_map[key]
        else:
            with self.lock:
                if key in self.bucket_map:
                    return self.bucket_map[key]
                rate = Rate(max_requests, window_seconds * 1000)
                limiter = Limiter(rate)
                self.bucket_map[key] = limiter
                return limiter

    async def allow_request(self, key, max_requests, window_seconds, await_times=10, weight=1) -> bool:
        """
            尝试获取令牌,等待时间最长约为一个周期的时间(不小于10秒)
        """
        bucket = self.get_bucket(key, max_requests, window_seconds)
        try:
            if bucket.try_acquire(key):
                return True
            return False
        except BucketFullException:
            if await_times <= 0:
                return False
            await asyncio.sleep(max(1, window_seconds / 10))
            return await self.allow_request(key, max_requests, window_seconds, await_times - 1, weight)


bucket_server = TokenBucketServer()

if __name__ == '__main__':
    async def main():
        """演示实际使用"""
        bucket_server = TokenBucketServer()
        key = "demo_key"
        max_requests = 5
        window_seconds = 1

        print("测试快速连续请求:")
        for i in range(10):
            allowed = await bucket_server.allow_request(key, max_requests, window_seconds, 0)
            print(f"请求 {i + 1}: {'通过' if allowed else '限流'}")

        print("\n等待1秒后...")
        await asyncio.sleep(1)

        print("再次测试:")
        for i in range(3):
            allowed = await bucket_server.allow_request(key, max_requests, window_seconds)
            print(f"请求 {i + 1}: {'通过' if allowed else '限流'}")
    asyncio.run(main())