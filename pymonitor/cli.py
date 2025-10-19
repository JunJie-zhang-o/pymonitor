"""命令行接口模块"""
import time
import json
import logging
from typing import Optional
from pymonitor.collectors.cpu_collector import CPUCollector
from pymonitor.collectors.memory import MemoryCollector
from pymonitor.collectors.disk import DiskCollector

# 配置日志
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class PyMonitorCLI:
    """PyMonitor命令行接口"""
    
    def __init__(self):
        self.cpu_collector = CPUCollector()
        self.memory_collector = MemoryCollector()
        self.disk_collector = DiskCollector()
    
    def cpu(self, 
            interval: int = 2, 
            count: Optional[int] = None, 
            format: str = "text",
            temp: bool = False,
            per_core: bool = False,
            no_color: bool = False):
        """
        监控CPU信息
        
        Args:
            interval: 数据刷新间隔（秒），默认2秒
            count: 采集次数，默认持续运行
            format: 输出格式 (json/text)，默认text
            temp: 是否显示温度信息，默认False
            per_core: 是否显示每个核心的详细信息，默认False
            no_color: 禁用颜色输出，默认启用颜色
        """
        iteration = 0
        try:
            while count is None or iteration < count:
                cpu_info = self.cpu_collector.collect()
                
                if format == "json":
                    print(cpu_info.to_json(indent=2))
                else:
                    self._print_cpu_text(cpu_info, temp, per_core, no_color)
                
                iteration += 1
                if count is None or iteration < count:
                    time.sleep(interval)
        except KeyboardInterrupt:
            print("\n监控已停止")
    
    def memory(self,
               interval: int = 2,
               count: Optional[int] = None,
               format: str = "text",
               no_color: bool = False):
        """
        监控内存信息
        
        Args:
            interval: 数据刷新间隔（秒），默认2秒
            count: 采集次数，默认持续运行
            format: 输出格式 (json/text)，默认text
            no_color: 禁用颜色输出，默认启用颜色
        """
        iteration = 0
        try:
            while count is None or iteration < count:
                memory_info = self.memory_collector.collect()
                
                if format == "json":
                    print(memory_info.to_json(indent=2))
                else:
                    self._print_memory_text(memory_info, no_color)
                
                iteration += 1
                if count is None or iteration < count:
                    time.sleep(interval)
        except KeyboardInterrupt:
            print("\n监控已停止")
    
    def disk(self,
             interval: int = 2,
             count: Optional[int] = None,
             format: str = "text",
             no_color: bool = False):
        """
        监控磁盘信息
        
        Args:
            interval: 数据刷新间隔（秒），默认2秒
            count: 采集次数，默认持续运行
            format: 输出格式 (json/text)，默认text
            no_color: 禁用颜色输出，默认启用颜色
        """
        iteration = 0
        try:
            while count is None or iteration < count:
                disk_info = self.disk_collector.collect()
                
                if format == "json":
                    print(disk_info.to_json(indent=2))
                else:
                    self._print_disk_text(disk_info, no_color)
                
                iteration += 1
                if count is None or iteration < count:
                    time.sleep(interval)
        except KeyboardInterrupt:
            print("\n监控已停止")
    
    def all(self,
            interval: int = 2,
            count: Optional[int] = None,
            format: str = "text",
            no_color: bool = False):
        """
        监控所有系统信息
        
        Args:
            interval: 数据刷新间隔（秒），默认2秒
            count: 采集次数，默认持续运行
            format: 输出格式 (json/text)，默认text
            no_color: 禁用颜色输出，默认启用颜色
        """
        iteration = 0
        try:
            while count is None or iteration < count:
                cpu_info = self.cpu_collector.collect()
                memory_info = self.memory_collector.collect()
                disk_info = self.disk_collector.collect()
                
                if format == "json":
                    all_info = {
                        "cpu": cpu_info.to_dict(),
                        "memory": memory_info.to_dict(),
                        "disk": disk_info.to_dict()
                    }
                    print(json.dumps(all_info, indent=2))
                else:
                    print("\033[2J\033[H" if not no_color else "\n" + "="*80)
                    self._print_cpu_text(cpu_info, True, False, no_color)
                    print()
                    self._print_memory_text(memory_info, no_color)
                    print()
                    self._print_disk_text(disk_info, no_color)
                
                iteration += 1
                if count is None or iteration < count:
                    time.sleep(interval)
        except KeyboardInterrupt:
            print("\n监控已停止")
    
    def _print_cpu_text(self, cpu_info, show_temp, show_cores, no_color):
        """打印CPU文本格式信息"""
        def color(text, code):
            return text if no_color else f"\033[{code}m{text}\033[0m"
        
        print(color("="*60, "1;36"))
        print(color("CPU 信息", "1;33"))
        print(color("-"*60, "36"))
        print(f"型号: {cpu_info.model}")
        print(f"物理核心: {cpu_info.physical_cores} | 逻辑核心: {cpu_info.logical_cores}")
        print(f"总体使用率: {color(f'{cpu_info.total_usage:.1f}%', '1;32' if cpu_info.total_usage < 50 else '1;31')}")
        print(f"当前频率: {cpu_info.frequency.current} MHz")
        
        if show_temp and cpu_info.temperature:
            temp_color = "1;32" if cpu_info.temperature < 60 else "1;33" if cpu_info.temperature < 80 else "1;31"
            print(f"温度: {color(f'{cpu_info.temperature:.1f}°C', temp_color)}")
        
        if cpu_info.load_avg:
            print(f"负载平均值: {cpu_info.load_avg[0]:.2f}, {cpu_info.load_avg[1]:.2f}, {cpu_info.load_avg[2]:.2f}")
        
        if show_cores and cpu_info.cores:
            print(color("\n各核心状态:", "1;33"))
            print(f"{'核心ID':<8} {'使用率':<10} {'频率':<12} {'温度':<10}")
            print(color("-"*50, "36"))
            for core in cpu_info.cores:
                temp_str = f"{core.temperature:.1f}°C" if core.temperature else "N/A"
                print(f"CPU{core.id:<5} {core.usage:>6.1f}%   {core.frequency:>6} MHz  {temp_str}")
    
    def _print_memory_text(self, memory_info, no_color):
        """打印内存文本格式信息"""
        def color(text, code):
            return text if no_color else f"\033[{code}m{text}\033[0m"
        
        print(color("="*60, "1;36"))
        print(color("内存信息", "1;33"))
        print(color("-"*60, "36"))
        print(f"类型: {memory_info.type} | 频率: {memory_info.frequency} MHz")
        print(f"总内存: {memory_info.total:,} MB")
        print(f"已使用: {memory_info.used:,} MB")
        print(f"空闲: {memory_info.free:,} MB")
        
        usage_color = "1;32" if memory_info.percentage < 60 else "1;33" if memory_info.percentage < 85 else "1;31"
        print(f"使用率: {color(f'{memory_info.percentage:.1f}%', usage_color)}")
    
    def _print_disk_text(self, disk_info, no_color):
        """打印磁盘文本格式信息"""
        def color(text, code):
            return text if no_color else f"\033[{code}m{text}\033[0m"
        
        from pymonitor.utils.convert import DataConverter
        converter = DataConverter()
        
        print(color("="*60, "1;36"))
        print(color("磁盘信息 (/home)", "1;33"))
        print(color("-"*60, "36"))
        print(f"总空间: {converter.format_bytes(disk_info.space.total_space)}")
        print(f"已使用: {converter.format_bytes(disk_info.space.used_space)}")
        print(f"剩余: {converter.format_bytes(disk_info.space.free_space)}")
        
        usage_color = "1;32" if disk_info.space.usage_percent < 70 else "1;33" if disk_info.space.usage_percent < 90 else "1;31"
        print(f"使用率: {color(f'{disk_info.space.usage_percent:.1f}%', usage_color)}")
        
        print(f"\nIO速度:")
        print(f"  读取: {converter.format_speed(disk_info.io.read_speed)}")
        print(f"  写入: {converter.format_speed(disk_info.io.write_speed)}")


def main():
    """主入口函数"""
    import fire
    fire.Fire(PyMonitorCLI)


if __name__ == "__main__":
    main()
