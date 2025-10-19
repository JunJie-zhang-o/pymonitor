"""磁盘模块测试"""
import pytest
from datetime import datetime
from pymonitor.models.disk import DiskInfo, DiskSpaceInfo, DiskIOInfo
from pymonitor.collectors.disk import DiskCollector


def test_disk_space_info_model():
    """测试DiskSpaceInfo数据模型"""
    space = DiskSpaceInfo(
        total_space=1000000000,
        used_space=500000000,
        free_space=500000000,
        usage_percent=50.0
    )
    
    assert space.total_space == 1000000000
    assert space.used_space == 500000000
    assert space.usage_percent == 50.0
    
    data = space.to_dict()
    assert isinstance(data, dict)
    assert data["total_space"] == 1000000000


def test_disk_io_info_model():
    """测试DiskIOInfo数据模型"""
    io_info = DiskIOInfo(
        read_speed=1024000.0,
        write_speed=512000.0,
        read_bytes=10240000,
        write_bytes=5120000
    )
    
    assert io_info.read_speed == 1024000.0
    assert io_info.write_speed == 512000.0
    
    data = io_info.to_dict()
    assert data["read_speed"] == 1024000.0


def test_disk_info_model():
    """测试DiskInfo数据模型"""
    space = DiskSpaceInfo(
        total_space=1000000000,
        used_space=500000000,
        free_space=500000000,
        usage_percent=50.0
    )
    io_info = DiskIOInfo(
        read_speed=1024000.0,
        write_speed=512000.0,
        read_bytes=10240000,
        write_bytes=5120000
    )
    
    disk = DiskInfo(
        timestamp=datetime.now(),
        space=space,
        io=io_info
    )
    
    assert disk.space.total_space == 1000000000
    assert disk.io.read_speed == 1024000.0
    
    # 测试序列化
    data = disk.to_dict()
    assert isinstance(data, dict)
    assert "space" in data
    assert "io" in data


def test_disk_collector_instantiation():
    """测试磁盘采集器实例化"""
    collector = DiskCollector()
    assert collector is not None
    assert hasattr(collector, 'collect')


def test_disk_collector_collect():
    """测试磁盘信息收集"""
    collector = DiskCollector()
    disk_info = collector.collect()
    
    assert isinstance(disk_info, DiskInfo)
    assert disk_info.space.total_space > 0
    assert disk_info.space.usage_percent >= 0
    assert disk_info.space.usage_percent <= 100
