"""数据格式转换工具"""
from typing import Union


class DataConverter:
    """数据格式转换工具"""
    
    @staticmethod
    def bytes_to_mb(bytes_value: int) -> float:
        """字节转MB"""
        return round(bytes_value / (1024 * 1024), 2)
    
    @staticmethod
    def bytes_to_gb(bytes_value: int) -> float:
        """字节转GB"""
        return round(bytes_value / (1024 * 1024 * 1024), 2)
    
    @staticmethod
    def khz_to_mhz(khz_value: int) -> int:
        """KHz转MHz"""
        return khz_value // 1000
    
    @staticmethod
    def milli_celsius_to_celsius(milli_celsius: int) -> float:
        """毫摄氏度转摄氏度"""
        return round(milli_celsius / 1000.0, 1)
    
    @staticmethod
    def format_bytes(bytes_value: int, precision: int = 2) -> str:
        """
        格式化字节数为人类可读格式
        
        Args:
            bytes_value: 字节数
            precision: 小数精度
            
        Returns:
            格式化后的字符串，如 "1.23 GB"
        """
        units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
        value = float(bytes_value)
        unit_index = 0
        
        while value >= 1024 and unit_index < len(units) - 1:
            value /= 1024
            unit_index += 1
        
        return f"{value:.{precision}f} {units[unit_index]}"
    
    @staticmethod
    def format_speed(bytes_per_sec: float, precision: int = 2) -> str:
        """
        格式化速度为人类可读格式
        
        Args:
            bytes_per_sec: 每秒字节数
            precision: 小数精度
            
        Returns:
            格式化后的字符串，如 "1.23 MB/s"
        """
        units = ['B/s', 'KB/s', 'MB/s', 'GB/s', 'TB/s']
        value = float(bytes_per_sec)
        unit_index = 0
        
        while value >= 1024 and unit_index < len(units) - 1:
            value /= 1024
            unit_index += 1
        
        return f"{value:.{precision}f} {units[unit_index]}"
