from datetime import datetime
from typing import Dict, Optional
import logging
import sh
from pymonitor.collectors.base import BaseCollector
from pymonitor.models.memory import MemoryInfo

logger = logging.getLogger(__name__)


class MemoryCollector(BaseCollector):
    """内存信息收集器"""

    def __init__(self):
        """初始化收集器"""
        # 缓存内存硬件信息，因为这些信息不会经常变化
        self._memory_type = None
        self._memory_frequency = None
        self._init_hardware_info()

    def _init_hardware_info(self) -> None:
        """初始化内存硬件信息"""
        try:
            # 需要root权限运行dmidecode
            try:
                memory_info = sh.dmidecode("--type", "memory")
                memory_str = str(memory_info)
                self._memory_type, self._memory_frequency = self._parse_dmidecode_output(memory_str)
            except (sh.ErrorReturnCode, sh.CommandNotFound):
                logger.debug("dmidecode command not available or requires root")
                self._memory_type = "Unknown"
                self._memory_frequency = 0
        except Exception as e:
            logger.debug(f"Failed to get memory hardware info: {e}")
            # 如果无法获取硬件信息，使用默认值
            self._memory_type = "Unknown"
            self._memory_frequency = 0
    
    def _parse_dmidecode_output(self, output: str) -> tuple:
        """
        解析dmidecode输出获取内存类型和频率
        
        Args:
            output: dmidecode命令输出
            
        Returns:
            (内存类型, 频率)元组
        """
        mem_type = "Unknown"
        frequency = 0
        
        try:
            lines = output.split('\n')
            for i, line in enumerate(lines):
                line = line.strip()
                # 查找内存类型，格式如: "Type: DDR4"
                if line.startswith("Type:") and "DDR" in line:
                    mem_type = line.split(":", 1)[1].strip()
                # 查找频率，格式如: "Speed: 3200 MT/s" 或 "Configured Memory Speed: 3200 MHz"
                elif ("Speed:" in line or "Configured Memory Speed:" in line) and ("MT/s" in line or "MHz" in line):
                    speed_str = line.split(":", 1)[1].strip()
                    # 提取数字
                    parts = speed_str.split()
                    if parts and parts[0].isdigit():
                        frequency = int(parts[0])
        except Exception as e:
            logger.debug(f"Failed to parse dmidecode output: {e}")
        
        return mem_type, frequency

    def collect(self) -> MemoryInfo:
        """收集内存使用信息"""
        try:
            # 使用free命令获取内存使用情况
            try:
                mem_info = sh.free("-m")  # 以MB为单位
                lines = str(mem_info).split('\n')
            except (sh.ErrorReturnCode, sh.CommandNotFound) as e:
                logger.error(f"Failed to execute free command: {e}")
                raise Exception("Failed to execute free command")
            
            # 解析内存信息行
            mem_line = lines[1].split()
            total = int(mem_line[1])
            used = int(mem_line[2])
            free_mem = int(mem_line[3])

            # 计算使用百分比
            percentage = round((used / total) * 100, 2) if total > 0 else 0.0

            return MemoryInfo(
                timestamp=datetime.now(),
                total=total,
                used=used,
                free=free_mem,
                percentage=percentage,
                frequency=self._memory_frequency,
                type=self._memory_type
            )
        except Exception as e:
            logger.error(f"Failed to collect memory info: {e}")
            # 如果出现错误，返回默认值
            return MemoryInfo(
                timestamp=datetime.now(),
                total=0,
                used=0,
                free=0,
                percentage=0.0,
                frequency=0,
                type="Unknown"
            )