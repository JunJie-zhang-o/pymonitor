from time import sleep
from pymonitor.collectors.memory import MemoryCollector

def main():
    """内存监控示例"""
    collector = MemoryCollector()

    try:
        while True:
            # 收集内存信息
            memory_info = collector.collect()

            # 以人类可读的格式显示内存信息
            print("\n" + "="*50)
            print(f"Memory Status (Type: {memory_info.type}, Frequency: {memory_info.frequency}MHz)")
            print("-"*50)
            print(f"Total Memory: {memory_info.total:,} MB")
            print(f"Used Memory:  {memory_info.used:,} MB")
            print(f"Free Memory:  {memory_info.free:,} MB")
            print(f"Usage:        {memory_info.percentage:.1f}%")
            print("="*50)

            # 每2秒更新一次
            sleep(2)

    except KeyboardInterrupt:
        print("\nMonitoring stopped by user")

if __name__ == "__main__":
    main()