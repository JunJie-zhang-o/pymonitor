"""CPU模块测试"""
import pytest
from datetime import datetime
from pymonitor.models.cpu_info import CPUInfo, CPUCoreInfo, CPUFrequencyInfo
from pymonitor.collectors.cpu_collector import CPUCollector


def test_cpu_core_info_model():
    """测试CPUCoreInfo数据模型"""
    core = CPUCoreInfo(
        id=0,
        usage=45.5,
        frequency=2400,
        temperature=55.0
    )
    
    assert core.id == 0
    assert core.usage == 45.5
    assert core.frequency == 2400
    assert core.temperature == 55.0
    
    # 测试to_dict方法
    data = core.to_dict()
    assert isinstance(data, dict)
    assert data["id"] == 0
    assert data["usage"] == 45.5


def test_cpu_frequency_info_model():
    """测试CPUFrequencyInfo数据模型"""
    freq = CPUFrequencyInfo(current=2400, min=800, max=4500)
    
    assert freq.current == 2400
    assert freq.min == 800
    assert freq.max == 4500
    
    data = freq.to_dict()
    assert data["current"] == 2400


def test_cpu_info_model():
    """测试CPUInfo数据模型"""
    freq = CPUFrequencyInfo(current=2400, min=800, max=4500)
    core = CPUCoreInfo(id=0, usage=45.5, frequency=2400)
    
    info = CPUInfo(
        timestamp=datetime.now(),
        model="Intel Core i7",
        physical_cores=4,
        logical_cores=8,
        total_usage=35.5,
        frequency=freq,
        temperature=60.0,
        load_avg=[1.5, 1.2, 1.0],
        cores=[core]
    )
    
    assert info.model == "Intel Core i7"
    assert info.physical_cores == 4
    assert info.logical_cores == 8
    assert len(info.cores) == 1
    
    # 测试序列化
    data = info.to_dict()
    assert isinstance(data, dict)
    assert data["model"] == "Intel Core i7"
    
    # 测试JSON序列化
    json_str = info.to_json()
    assert isinstance(json_str, str)
    assert "Intel Core i7" in json_str


def test_cpu_collector_instantiation():
    """测试CPU采集器实例化"""
    collector = CPUCollector()
    assert collector is not None
    assert hasattr(collector, 'collect')


def test_cpu_collector_get_cpu_model():
    """测试获取CPU型号"""
    collector = CPUCollector()
    model = collector.get_cpu_model()
    assert isinstance(model, str)
    assert len(model) > 0


def test_cpu_collector_get_core_counts():
    """测试获取核心数"""
    collector = CPUCollector()
    physical, logical = collector.get_core_counts()
    assert isinstance(physical, int)
    assert isinstance(logical, int)
    assert physical > 0
    assert logical >= physical


def test_cpu_collector_get_load_average():
    """测试获取系统负载"""
    collector = CPUCollector()
    load_avg = collector.get_load_average()
    assert isinstance(load_avg, list)
    assert len(load_avg) == 3
    assert all(isinstance(x, float) for x in load_avg)
