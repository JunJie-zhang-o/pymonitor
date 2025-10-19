import json
from dataclasses import asdict, is_dataclass
from datetime import datetime
from typing import Any, Dict


class BaseModel:
    """基础数据模型类"""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        if is_dataclass(self):
            result = asdict(self)
            # 转换datetime对象为ISO格式字符串
            return self._convert_datetime(result)
        return self.__dict__
    
    def _convert_datetime(self, obj: Any) -> Any:
        """递归转换datetime对象为字符串"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {k: self._convert_datetime(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_datetime(item) for item in obj]
        return obj

    def to_json(self, indent: int = None) -> str:
        """
        转换为JSON格式
        
        Args:
            indent: JSON缩进空格数，None表示不缩进
            
        Returns:
            JSON字符串
        """
        return json.dumps(self.to_dict(), indent=indent)