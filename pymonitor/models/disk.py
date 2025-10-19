from dataclasses import dataclass
from datetime import datetime
from pymonitor.models.base import BaseModel

@dataclass
class DiskSpaceInfo(BaseModel):
    """磁盘空间信息 (针对/home目录)"""
    total_space: int      # 总空间 (bytes)
    used_space: int      # 已使用空间 (bytes)
    free_space: int      # 剩余空间 (bytes)
    usage_percent: float  # 使用率 (%)

@dataclass
class DiskIOInfo(BaseModel):
    """磁盘IO信息"""
    read_speed: float     # 读取速度 (bytes/s)
    write_speed: float    # 写入速度 (bytes/s)
    read_bytes: int      # 读取的总字节数
    write_bytes: int     # 写入的总字节数

@dataclass
class DiskInfo(BaseModel):
    """磁盘信息"""
    timestamp: datetime      # 采集时间戳
    space: DiskSpaceInfo    # 空间使用信息
    io: DiskIOInfo          # IO信息