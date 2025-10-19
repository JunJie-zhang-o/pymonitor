"""数据采集器模块"""
from .base import BaseCollector
from .cpu_collector import CPUCollector
from .memory import MemoryCollector
from .disk import DiskCollector

__all__ = ['BaseCollector', 'CPUCollector', 'MemoryCollector', 'DiskCollector']
