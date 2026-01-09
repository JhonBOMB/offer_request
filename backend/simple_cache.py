import time
import json
import hashlib

class SimpleCache:
    """
    一个简单的带有TTL（过期时间）的内存缓存实现。
    """
    def __init__(self, default_ttl=3600):
        self.cache = {}
        self.default_ttl = default_ttl

    def _generate_key(self, prefix, params):
        """生成唯一的缓存 Key"""
        if isinstance(params, dict):
            # 确保字典排序，保证 Key 一致性
            param_str = json.dumps(params, sort_keys=True, ensure_ascii=False)
        else:
            param_str = str(params)
        
        # 使用 MD5 生成简短的 Key
        return f"{prefix}:{hashlib.md5(param_str.encode('utf-8')).hexdigest()}"

    def get(self, prefix, params):
        """获取缓存"""
        key = self._generate_key(prefix, params)
        if key in self.cache:
            item = self.cache[key]
            if item['expire_at'] > time.time():
                return item['data']
            else:
                # 过期删除
                del self.cache[key]
        return None

    def set(self, prefix, params, data, ttl=None):
        """设置缓存"""
        key = self._generate_key(prefix, params)
        expire_at = time.time() + (ttl if ttl is not None else self.default_ttl)
        self.cache[key] = {
            'data': data,
            'expire_at': expire_at
        }

    def clear(self):
        """清空缓存"""
        self.cache.clear()
