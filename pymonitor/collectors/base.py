from typing import Any

class BaseCollector:
    """采集器基类，定义通用接口"""
    def collect(self) -> Any:
        """采集数据"""
        raise NotImplementedError("Subclasses must implement collect method")