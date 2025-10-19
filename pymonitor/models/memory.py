from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from .base import BaseModel


@dataclass
class MemoryInfo(BaseModel):
    """系统内存信息"""
    timestamp: datetime      # 采集时间戳
    total: int             # 总内存(MB)
    used: int             # 已使用内存(MB)
    free: int             # 空闲内存(MB)
    percentage: float      # 使用百分比
    frequency: int        # 内存频率(MHz)
    type: str            # 内存类型(如DDR4)