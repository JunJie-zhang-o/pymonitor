from datetime import datetime
import os
import time
import logging
from typing import Dict, Optional
from pymonitor.collectors.base import BaseCollector
from pymonitor.models.disk import DiskInfo, DiskSpaceInfo, DiskIOInfo

logger = logging.getLogger(__name__)

class DiskCollector(BaseCollector):
    """磁盘信息采集器"""
    def __init__(self):
        self._last_io_stats: Optional[Dict] = None
        self._last_io_time: Optional[float] = None

    def _get_disk_space(self) -> DiskSpaceInfo:
        """获取/home目录的磁盘空间信息"""
        home_dir = os.path.expanduser("~")
        stats = os.statvfs(home_dir)

        # 计算空间信息（以字节为单位）
        total = stats.f_blocks * stats.f_frsize
        free = stats.f_bfree * stats.f_frsize
        used = total - free
        usage_percent = (used / total) * 100 if total > 0 else 0.0

        return DiskSpaceInfo(
            total_space=total,
            used_space=used,
            free_space=free,
            usage_percent=usage_percent
        )

    def _get_io_stats(self) -> Dict:
        """从/proc/diskstats读取IO统计信息"""
        try:
            with open("/proc/diskstats", "r") as f:
                for line in f:
                    fields = line.strip().split()
                    # 检查主要块设备（排除分区）
                    # 主要设备：sda, sdb, nvme0n1, vda等
                    if len(fields) >= 14:
                        device = fields[2]
                        # 匹配主设备，排除分区（sda1, nvme0n1p1等）
                        if (device.startswith(("sd", "nvme", "vd", "hd")) and 
                            not any(c.isdigit() for c in device[-2:]) or 
                            device.endswith("n1")):  # nvme设备特殊处理
                            return {
                                "device": device,
                                "read_sectors": int(fields[5]),
                                "write_sectors": int(fields[9]),
                                "read_time_ms": int(fields[6]),
                                "write_time_ms": int(fields[10])
                            }
        except Exception as e:
            logger.debug(f"Failed to read diskstats: {e}")
        return {}

    def _calculate_io_speed(self) -> DiskIOInfo:
        """计算磁盘IO速度"""
        current_stats = self._get_io_stats()
        current_time = time.time()

        if not current_stats or self._last_io_stats is None:
            self._last_io_stats = current_stats
            self._last_io_time = current_time
            return DiskIOInfo(
                read_speed=0.0,
                write_speed=0.0,
                read_bytes=0,
                write_bytes=0
            )

        # 计算时间差（秒）
        time_diff = current_time - self._last_io_time

        if time_diff <= 0:
            return DiskIOInfo(
                read_speed=0.0,
                write_speed=0.0,
                read_bytes=0,
                write_bytes=0
            )

        # 计算读写速度（字节/秒）
        sector_size = 512  # 扇区大小通常是512字节
        read_sectors_diff = current_stats["read_sectors"] - self._last_io_stats["read_sectors"]
        write_sectors_diff = current_stats["write_sectors"] - self._last_io_stats["write_sectors"]

        read_speed = (read_sectors_diff * sector_size) / time_diff
        write_speed = (write_sectors_diff * sector_size) / time_diff

        # 更新上次的统计信息
        self._last_io_stats = current_stats
        self._last_io_time = current_time

        return DiskIOInfo(
            read_speed=read_speed,
            write_speed=write_speed,
            read_bytes=current_stats["read_sectors"] * sector_size,
            write_bytes=current_stats["write_sectors"] * sector_size
        )

    def collect(self) -> DiskInfo:
        """采集磁盘信息"""
        return DiskInfo(
            timestamp=datetime.now(),
            space=self._get_disk_space(),
            io=self._calculate_io_speed()
        )