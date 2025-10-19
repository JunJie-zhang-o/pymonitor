"""工具模块测试"""
import pytest
from pymonitor.utils.command import CommandExecutor
from pymonitor.utils.convert import DataConverter


class TestCommandExecutor:
    """命令执行器测试"""
    
    def test_execute_simple_command(self):
        """测试执行简单命令"""
        executor = CommandExecutor()
        result = executor.execute("echo 'hello'")
        assert result is not None
        assert "hello" in result
    
    def test_execute_invalid_command(self):
        """测试执行无效命令"""
        executor = CommandExecutor()
        result = executor.execute("invalid_command_xyz_123")
        assert result is None
    
    def test_read_file(self):
        """测试读取文件"""
        executor = CommandExecutor()
        result = executor.read_file("/proc/loadavg")
        assert result is not None
        assert len(result) > 0
    
    def test_read_invalid_file(self):
        """测试读取不存在的文件"""
        executor = CommandExecutor()
        result = executor.read_file("/invalid/path/xyz123")
        assert result is None


class TestDataConverter:
    """数据转换器测试"""
    
    def test_bytes_to_mb(self):
        """测试字节转MB"""
        converter = DataConverter()
        result = converter.bytes_to_mb(1048576)  # 1 MB
        assert result == 1.0
        
        result = converter.bytes_to_mb(5242880)  # 5 MB
        assert result == 5.0
    
    def test_bytes_to_gb(self):
        """测试字节转GB"""
        converter = DataConverter()
        result = converter.bytes_to_gb(1073741824)  # 1 GB
        assert result == 1.0
    
    def test_khz_to_mhz(self):
        """测试KHz转MHz"""
        converter = DataConverter()
        result = converter.khz_to_mhz(2400000)
        assert result == 2400
    
    def test_milli_celsius_to_celsius(self):
        """测试毫摄氏度转摄氏度"""
        converter = DataConverter()
        result = converter.milli_celsius_to_celsius(45000)
        assert result == 45.0
    
    def test_format_bytes(self):
        """测试格式化字节数"""
        converter = DataConverter()
        
        result = converter.format_bytes(512)
        assert "512" in result and "B" in result
        
        result = converter.format_bytes(1024)
        assert "1.00 KB" == result
        
        result = converter.format_bytes(1048576)
        assert "1.00 MB" == result
        
        result = converter.format_bytes(1073741824)
        assert "1.00 GB" == result
    
    def test_format_speed(self):
        """测试格式化速度"""
        converter = DataConverter()
        
        result = converter.format_speed(1024)
        assert "1.00 KB/s" == result
        
        result = converter.format_speed(1048576)
        assert "1.00 MB/s" == result
