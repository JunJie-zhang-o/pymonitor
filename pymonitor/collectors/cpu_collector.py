from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging
from pathlib import Path
import sh
from pymonitor.collectors.base import BaseCollector
from pymonitor.models.cpu_info import CPUInfo, CPUCoreInfo, CPUFrequencyInfo

logger = logging.getLogger(__name__)


class CPUCollector(BaseCollector):
    """CPU信息采集器"""

    def __init__(self):
        self._last_cpu_stats: Optional[Dict[str, List[int]]] = None
        self._last_stat_time: Optional[datetime] = None

    def _read_file(self, path: str) -> str:
        """读取文件内容"""
        try:
            return Path(path).read_text().strip()
        except Exception as e:
            return ""

    def get_cpu_model(self) -> str:
        """获取CPU型号"""
        try:
            cpuinfo = self._read_file("/proc/cpuinfo")
            for line in cpuinfo.split("\n"):
                if "model name" in line:
                    return line.split(":")[1].strip()
            return "Unknown CPU"
        except Exception as e:
            return "Unknown CPU"

    def get_core_counts(self) -> Tuple[int, int]:
        """获取物理核心数和逻辑核心数"""
        try:
            # 获取逻辑核心数
            logical_cores = len(list(Path("/sys/devices/system/cpu").glob("cpu[0-9]*")))

            # 获取物理核心数
            cpuinfo = self._read_file("/proc/cpuinfo")
            physical_ids = set()
            for line in cpuinfo.split("\n"):
                if "physical id" in line:
                    physical_ids.add(line.split(":")[1].strip())
            physical_cores = len(physical_ids) or 1

            return physical_cores, logical_cores
        except Exception as e:
            return 1, 1

    def get_cpu_frequencies(self) -> CPUFrequencyInfo:
        """获取CPU频率信息"""
        try:
            freq_path = "/sys/devices/system/cpu/cpu0/cpufreq"
            current = int(self._read_file(f"{freq_path}/scaling_cur_freq")) // 1000
            min_freq = int(self._read_file(f"{freq_path}/scaling_min_freq")) // 1000
            max_freq = int(self._read_file(f"{freq_path}/scaling_max_freq")) // 1000
            return CPUFrequencyInfo(current=current, min=min_freq, max=max_freq)
        except Exception as e:
            return CPUFrequencyInfo(current=0, min=0, max=0)

    def get_core_frequencies(self) -> Dict[int, int]:
        """获取每个核心的当前频率"""
        frequencies = {}
        cpu_path = Path("/sys/devices/system/cpu")
        for cpu_dir in cpu_path.glob("cpu[0-9]*"):
            try:
                cpu_num = int(cpu_dir.name[3:])
                freq_file = cpu_dir / "cpufreq" / "scaling_cur_freq"
                if freq_file.exists():
                    freq = int(freq_file.read_text().strip()) // 1000  # 转换为MHz
                    frequencies[cpu_num] = freq
            except Exception:
                continue
        return frequencies

    def _parse_proc_stat(self) -> Dict[str, List[int]]:
        """解析/proc/stat文件获取CPU使用情况"""
        try:
            cpu_stats = {}
            stat_content = self._read_file("/proc/stat")
            for line in stat_content.split("\n"):
                if line.startswith("cpu"):
                    parts = line.split()
                    cpu_id = parts[0]
                    values = [int(x) for x in parts[1:]]
                    cpu_stats[cpu_id] = values
            return cpu_stats
        except Exception:
            return {}

    def get_cpu_usage(self) -> Tuple[float, Dict[int, float]]:
        """获取CPU使用率（总体和每个核心）"""
        current_stats = self._parse_proc_stat()
        current_time = datetime.now()

        if not self._last_cpu_stats or not self._last_stat_time:
            self._last_cpu_stats = current_stats
            self._last_stat_time = current_time
            return 0.0, {}

        total_usage = 0.0
        core_usage = {}

        try:
            # 计算总体CPU使用率
            prev = self._last_cpu_stats['cpu']
            curr = current_stats['cpu']
            total_usage = self._calculate_usage(prev, curr)

            # 计算每个核心的使用率
            for cpu_id, curr_values in current_stats.items():
                if cpu_id == 'cpu' or cpu_id not in self._last_cpu_stats:
                    continue
                prev_values = self._last_cpu_stats[cpu_id]
                core_num = int(cpu_id[3:])
                core_usage[core_num] = self._calculate_usage(prev_values, curr_values)

        except Exception as e:
            pass

        self._last_cpu_stats = current_stats
        self._last_stat_time = current_time

        return total_usage, core_usage

    def _calculate_usage(self, prev: List[int], curr: List[int]) -> float:
        """计算CPU使用率"""
        if len(prev) < 4 or len(curr) < 4:
            return 0.0

        # CPU时间值的位置：user(0), nice(1), system(2), idle(3)
        prev_idle = prev[3]
        curr_idle = curr[3]

        prev_total = sum(prev)
        curr_total = sum(curr)

        total_diff = curr_total - prev_total
        if total_diff == 0:
            return 0.0

        idle_diff = curr_idle - prev_idle
        return round((1.0 - idle_diff / total_diff) * 100, 2)

    def get_cpu_temperature(self) -> Tuple[Optional[float], Dict[int, float]]:
        """获取CPU温度（总体和每个核心）"""
        try:
            # 尝试使用lm-sensors
            try:
                sensors_output = sh.sensors()
                sensors_str = str(sensors_output)
                temperatures = self._parse_sensors_output(sensors_str)
                if temperatures:
                    avg_temp = sum(temperatures.values()) / len(temperatures)
                    return avg_temp, temperatures
            except (sh.ErrorReturnCode, sh.CommandNotFound):
                logger.debug("sensors command not available")

            # 如果没有lm-sensors，尝试直接读取系统文件
            thermal_zones = Path("/sys/class/thermal").glob("thermal_zone*")
            temperatures = {}
            total_temp = 0
            count = 0

            for zone in thermal_zones:
                try:
                    type_path = zone / "type"
                    temp_path = zone / "temp"
                    if type_path.exists() and temp_path.exists():
                        zone_type = type_path.read_text().strip()
                        if "x86_pkg_temp" in zone_type or "cpu" in zone_type.lower():
                            temp = float(temp_path.read_text().strip()) / 1000
                            zone_id = int(zone.name.replace("thermal_zone", ""))
                            temperatures[zone_id] = temp
                            total_temp += temp
                            count += 1
                except Exception as e:
                    logger.debug(f"Failed to read temperature from {zone}: {e}")
                    continue

            avg_temp = total_temp / count if count > 0 else None
            return avg_temp, temperatures

        except Exception as e:
            logger.warning(f"Failed to get CPU temperature: {e}")
            return None, {}
    
    def _parse_sensors_output(self, output: str) -> Dict[int, float]:
        """
        解析sensors命令输出获取CPU温度
        
        Args:
            output: sensors命令输出
            
        Returns:
            核心ID到温度的映射
        """
        temperatures = {}
        try:
            lines = output.split('\n')
            core_id = 0
            for line in lines:
                line = line.strip()
                # 查找包含Core或Package的行，格式如: "Core 0:  +45.0°C"
                if ('Core' in line or 'Package' in line) and '°C' in line:
                    parts = line.split(':')
                    if len(parts) >= 2:
                        temp_str = parts[1].strip().split()[0]
                        # 移除+号和°C
                        temp_str = temp_str.replace('+', '').replace('°C', '')
                        try:
                            temp = float(temp_str)
                            temperatures[core_id] = temp
                            core_id += 1
                        except ValueError:
                            continue
        except Exception as e:
            logger.debug(f"Failed to parse sensors output: {e}")
        
        return temperatures

    def get_load_average(self) -> List[float]:
        """获取系统负载"""
        try:
            loadavg = self._read_file("/proc/loadavg")
            return [float(x) for x in loadavg.split()[:3]]
        except Exception:
            return [0.0, 0.0, 0.0]

    def collect(self) -> CPUInfo:
        """收集所有CPU信息"""
        # 获取基本信息
        physical_cores, logical_cores = self.get_core_counts()
        model = self.get_cpu_model()
        frequency_info = self.get_cpu_frequencies()
        core_frequencies = self.get_core_frequencies()

        # 获取使用率
        total_usage, core_usage = self.get_cpu_usage()

        # 获取温度
        total_temp, core_temps = self.get_cpu_temperature()

        # 获取负载
        load_avg = self.get_load_average()

        # 构建每个核心的信息
        cores = []
        for core_id in range(logical_cores):
            core = CPUCoreInfo(
                id=core_id,
                usage=core_usage.get(core_id, 0.0),
                frequency=core_frequencies.get(core_id, 0),
                temperature=core_temps.get(core_id)
            )
            cores.append(core)

        # 构建完整的CPU信息
        return CPUInfo(
            timestamp=datetime.now(),
            model=model,
            physical_cores=physical_cores,
            logical_cores=logical_cores,
            total_usage=total_usage,
            frequency=frequency_info,
            temperature=total_temp,
            load_avg=load_avg,
            cores=cores
        )