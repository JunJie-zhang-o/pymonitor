#!/usr/bin/env python3
"""
PyMonitor 统一引用方式示例
展示如何从 pymonitor 顶层直接导入所有组件
"""

# 方式1: 从pymonitor顶层直接导入（推荐）
from pymonitor import (
    CPUCollector,
    MemoryCollector,
    DiskCollector,
    DataConverter
)

# 方式2: 也可以从子模块导入
# from pymonitor.collectors import CPUCollector
# from pymonitor.models import CPUInfo
# from pymonitor.utils import DataConverter


def main():
    print("PyMonitor - 统一引用方式示例")
    print("="*60)
    
    # 创建采集器实例
    cpu_collector = CPUCollector()
    memory_collector = MemoryCollector()
    disk_collector = DiskCollector()
    
    # 创建数据转换器
    converter = DataConverter()
    
    # 采集CPU信息
    print("\n📊 CPU信息:")
    cpu_info = cpu_collector.collect()
    print(f"  型号: {cpu_info.model}")
    print(f"  物理核心: {cpu_info.physical_cores}")
    print(f"  逻辑核心: {cpu_info.logical_cores}")
    print(f"  使用率: {cpu_info.total_usage:.1f}%")
    print(f"  频率: {cpu_info.frequency.current} MHz")
    if cpu_info.temperature:
        print(f"  温度: {cpu_info.temperature:.1f}°C")
    if cpu_info.load_avg:
        print(f"  负载: {cpu_info.load_avg[0]:.2f}, {cpu_info.load_avg[1]:.2f}, {cpu_info.load_avg[2]:.2f}")
    
    # 采集内存信息
    print("\n💾 内存信息:")
    memory_info = memory_collector.collect()
    print(f"  总内存: {memory_info.total:,} MB")
    print(f"  已使用: {memory_info.used:,} MB")
    print(f"  空闲: {memory_info.free:,} MB")
    print(f"  使用率: {memory_info.percentage:.1f}%")
    print(f"  类型: {memory_info.type}")
    if memory_info.frequency > 0:
        print(f"  频率: {memory_info.frequency} MHz")
    
    # 采集磁盘信息
    print("\n💿 磁盘信息 (/home):")
    disk_info = disk_collector.collect()
    print(f"  总空间: {converter.format_bytes(disk_info.space.total_space)}")
    print(f"  已使用: {converter.format_bytes(disk_info.space.used_space)}")
    print(f"  剩余: {converter.format_bytes(disk_info.space.free_space)}")
    print(f"  使用率: {disk_info.space.usage_percent:.1f}%")
    print(f"  读取速度: {converter.format_speed(disk_info.io.read_speed)}")
    print(f"  写入速度: {converter.format_speed(disk_info.io.write_speed)}")
    
    # JSON输出示例
    print("\n📄 JSON输出示例:")
    print(cpu_info.to_json(indent=2)[:200] + "...")
    
    print("\n" + "="*60)
    print("✅ 统一引用方式示例完成")


if __name__ == "__main__":
    main()
