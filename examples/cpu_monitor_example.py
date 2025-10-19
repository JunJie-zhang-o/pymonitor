#!/usr/bin/env python3
import time
from pymonitor.collectors.cpu_collector import CPUCollector

def main():
    collector = CPUCollector()

    print("启动CPU监控...")
    print("-" * 50)

    try:
        while True:
            cpu_info = collector.collect()

            # 打印基本信息
            print(f"\033[2J\033[H")  # 清屏
            print(f"CPU型号: {cpu_info.model}")
            print(f"物理核心数: {cpu_info.physical_cores}")
            print(f"逻辑核心数: {cpu_info.logical_cores}")
            print(f"总体使用率: {cpu_info.total_usage:.1f}%")
            print(f"当前频率: {cpu_info.frequency.current}MHz")

            if cpu_info.temperature:
                print(f"CPU温度: {cpu_info.temperature:.1f}°C")

            if cpu_info.load_avg:
                print(f"负载平均值: {cpu_info.load_avg[0]:.2f}, {cpu_info.load_avg[1]:.2f}, {cpu_info.load_avg[2]:.2f}")

            print("\n各核心状态:")
            print("核心ID  使用率    频率    温度")
            print("-" * 40)

            for core in cpu_info.cores:
                temp_str = f"{core.temperature:.1f}°C" if core.temperature else "N/A"
                print(f"CPU{core.id:<6} {core.usage:>5.1f}%  {core.frequency:>4}MHz  {temp_str}")

            time.sleep(2)

    except KeyboardInterrupt:
        print("\n停止监控")

if __name__ == "__main__":
    main()