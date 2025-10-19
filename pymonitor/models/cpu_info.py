from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from .base import BaseModel


@dataclass
class CPUCoreInfo(BaseModel):
    """单个CPU核心的信息"""
    id: int
    usage: float
    frequency: int  # MHz
    temperature: Optional[float] = None


@dataclass
class CPUFrequencyInfo(BaseModel):
    """CPU频率信息"""
    current: int  # MHz
    min: int     # MHz
    max: int     # MHz


@dataclass
class CPUInfo(BaseModel):
    """CPU整体信息"""
    timestamp: datetime
    model: str
    physical_cores: int
    logical_cores: int
    total_usage: float
    frequency: CPUFrequencyInfo
    temperature: Optional[float] = None
    load_avg: List[float] = field(default_factory=list)
    cores: List[CPUCoreInfo] = field(default_factory=list)