"""
pymonitor - A system monitoring tool similar to htop/btop
"""

__version__ = "0.1.0"

# 导出主要组件，支持从pymonitor直接导入
from pymonitor.collectors import (
    BaseCollector,
    CPUCollector,
    MemoryCollector,
    DiskCollector
)

from pymonitor.models import (
    BaseModel,
    CPUInfo,
    CPUCoreInfo,
    CPUFrequencyInfo,
    MemoryInfo,
    DiskInfo,
    DiskSpaceInfo,
    DiskIOInfo
)

from pymonitor.utils import (
    CommandExecutor,
    DataConverter
)

__all__ = [
    '__version__',
    # Collectors
    'BaseCollector',
    'CPUCollector',
    'MemoryCollector',
    'DiskCollector',
    # Models
    'BaseModel',
    'CPUInfo',
    'CPUCoreInfo',
    'CPUFrequencyInfo',
    'MemoryInfo',
    'DiskInfo',
    'DiskSpaceInfo',
    'DiskIOInfo',
    # Utils
    'CommandExecutor',
    'DataConverter',
]