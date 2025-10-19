import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime

from pymonitor.models.memory import MemoryInfo
from pymonitor.collectors.memory import MemoryCollector

# 模拟free命令的输出
MOCK_FREE_OUTPUT = """              total        used        free      shared  buff/cache   available
Mem:           15906        5120        8374         504        2412       10282
Swap:          16384         412       15972""".encode()

def test_memory_info_model():
    """测试MemoryInfo数据模型"""
    info = MemoryInfo(
        timestamp=datetime.now(),
        total=16000,
        used=5000,
        free=11000,
        percentage=31.25,
        frequency=3200,
        type="DDR4"
    )

    data = info.to_dict()
    assert isinstance(data, dict)
    assert data["total"] == 16000
    assert data["used"] == 5000
    assert data["free"] == 11000
    assert data["percentage"] == 31.25
    assert data["frequency"] == 3200
    assert data["type"] == "DDR4"

@patch('sh.free')
def test_memory_collector(mock_free):
    """测试内存收集器"""
    # 模拟free命令输出
    mock_free.return_value = MagicMock(stdout=MOCK_FREE_OUTPUT)

    collector = MemoryCollector()
    info = collector.collect()

    assert isinstance(info, MemoryInfo)
    assert info.total == 15906  # 总内存
    assert info.used == 5120    # 已使用
    assert info.free == 8374    # 空闲
    assert abs(info.percentage - 32.19) < 0.1  # 使用百分比约32.19%
    assert isinstance(info.frequency, int)
    assert isinstance(info.type, str)

@patch('sh.free')
def test_memory_collector_error_handling(mock_free):
    """测试内存收集器的错误处理"""
    # 模拟命令执行失败
    mock_free.side_effect = Exception("Command failed")

    collector = MemoryCollector()
    info = collector.collect()

    # 验证返回默认值
    assert isinstance(info, MemoryInfo)
    assert info.total == 0
    assert info.used == 0
    assert info.free == 0
    assert info.percentage == 0.0
    assert info.type == "Unknown"