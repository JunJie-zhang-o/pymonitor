# Python系统性能监控项目讨论文档

## 项目目标
- 实现类似btop/htop的系统性能监控指标采集
- 使用sh库执行原生Linux命令获取系统状态
- 使用fire库实现命令行接口
- 专注于数据采集，不实现UI界面

## 待监控指标
1. CPU相关
   - CPU使用率
   - CPU负载
   - 进程CPU使用情况

2. 内存相关
   - 内存使用率
   - 内存分配情况
   - SWAP使用情况

3. 磁盘相关
   - 磁盘使用率
   - I/O状态
   - 读写速度

4. 网络相关
   - 网络接口状态
   - 带宽使用
   - 网络连接统计

## 技术方案讨论
### 1. 数据采集方案
专注于使用Linux原生命令(通过sh库执行)获取系统数据，参考htop/btop的实现：

#### CPU信息获取详细方案

1. CPU基本信息
```bash
# CPU型号
cat /proc/cpuinfo | grep "model name" | uniq
# CPU核心数
nproc
# 或
cat /proc/cpuinfo | grep "processor" | wc -l
# CPU物理核心数
cat /proc/cpuinfo | grep "physical id" | sort | uniq | wc -l
```

2. CPU频率信息
```bash
# 当前CPU频率（每个核心）
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq
# 最大频率
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_max_freq
# 最小频率
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_min_freq
```

3. CPU使用率
```bash
# 总体CPU使用率（需要计算delta值）
cat /proc/stat
# 每个核心的使用率
cat /proc/stat | grep "^cpu[0-9]"
```

4. CPU温度
```bash
# 使用sensors命令（需要安装lm-sensors包）
sensors
# 或直接读取系统文件
cat /sys/class/thermal/thermal_zone*/temp
# 或
cat /sys/class/hwmon/hwmon*/temp*_input
```

5. CPU负载
```bash
# 系统负载（1分钟，5分钟，15分钟）
cat /proc/loadavg
```

说明：
- CPU使用率计算需要采集两个时间点的/proc/stat数据
- 使用率计算公式：(idle2-idle1)/(total2-total1) * 100%
- 温度读数通常需要除以1000（系统文件中的值通常是毫摃氏度）
```

#### 内存信息获取
```bash
# 内存使用情况
free -m
# 详细内存信息
cat /proc/meminfo

# 具体进程内存使用
ps aux --sort=-%mem | head -n 11
```

#### 磁盘信息获取
```bash
# 磁盘使用率
df -h
# 磁盘IO状态
iostat -x 1 1
# 或者
cat /proc/diskstats
```

#### 网络信息获取
```bash
# 网络接口状态
ip -s link
# 或
cat /proc/net/dev

# 网络连接统计
netstat -ant
# 或
ss -tuln

# 带宽使用（需要计算delta）
cat /proc/net/dev
```

### 2. 项目结构建议
```python
pymonitor/                 # 项目根目录
├── pymonitor/            # 主要源码目录
│   ├── __init__.py      # 包初始化文件
│   ├── collectors/      # 数据采集器模块
│   │   ├── __init__.py
│   │   ├── base.py     # 基础采集器类
│   │   ├── cpu.py      # CPU信息采集
│   │   ├── memory.py   # 内存信息采集
│   │   ├── disk.py     # 磁盘信息采集
│   │   └── network.py  # 网络信息采集
│   ├── models/         # 数据模型模块
│   │   ├── __init__.py
│   │   ├── base.py    # 基础模型类
│   │   ├── cpu.py     # CPU数据模型
│   │   ├── memory.py  # 内存数据模型
│   │   ├── disk.py    # 磁盘数据模型
│   │   └── network.py # 网络数据模型
│   ├── utils/         # 工具函数模块
│   │   ├── __init__.py
│   │   ├── command.py # 命令执行工具
│   │   └── convert.py # 数据转换工具
│   └── cli.py         # 命令行接口
├── tests/              # 测试代码目录
│   ├── __init__.py
│   ├── test_collectors/
│   ├── test_models/
│   └── test_utils/
├── docs/              # 文档目录
│   ├── api/
│   └── usage/
├── examples/          # 示例代码
├── README.md         # 项目说明
├── setup.py         # 安装配置
├── requirements.txt  # 依赖要求
└── pyproject.toml   # 项目配置
```

#### 结构说明
1. 源代码目录 (pymonitor/)
   - 使用项目名称作为主包名
   - 包含所有Python源代码
   - 模块化组织，清晰的层次结构
   - 每个子包都有__init__.py

2. 测试目录 (tests/)
   - 测试目录结构与源码结构对应
   - 包含单元测试、集成测试
   - 便于运行特定模块的测试

3. 文档目录 (docs/)
   - API文档
   - 使用说明
   - 开发指南

4. 配置文件
   - setup.py：安装配置
   - requirements.txt：依赖要求
   - pyproject.toml：项目配置

#### 包管理特点
1. 规范的包结构
   - 使用项目名称作为包名
   - 便于pip安装和分发
   - 标准的Python包管理方式

2. 清晰的导入路径
   - 绝对导入：`from pymonitor.collectors import cpu`
   - 相对导入：`from .base import BaseCollector`
   - 避免循环导入

3. 模块划分
   - collectors：数据采集实现
   - models：数据结构定义
   - utils：通用工具函数
   - cli：命令行接口

### 3. 开发计划

#### 3.1 基础功能实现
1. [ ] 完成基础类的实现
   - [ ] BaseCollector
   - [ ] BaseModel
   - [ ] CommandExecutor
   - [ ] DataConverter

2. [ ] CPU监控功能
   - [ ] CPU数据模型
   - [ ] CPU采集器
   - [ ] 数据格式化输出

3. [ ] 命令行接口
   - [ ] 参数解析
   - [ ] 显示格式化
   - [ ] 交互模式

#### 3.2 功能优化
1. [ ] 数据采集优化
   - [ ] 优化温度获取（解析sensors输出）
   - [ ] 优化CPU使用率计算
   - [ ] 添加更多CPU指标

2. [ ] 性能优化
   - [ ] 异步数据采集
   - [ ] 数据缓存机制
   - [ ] 资源使用优化

3. [ ] 可用性提升
   - [ ] 完善错误处理
   - [ ] 添加日志记录
   - [ ] 改进配置管理

#### 3.3 测试与文档
1. [ ] 测试用例
   - [ ] 单元测试
   - [ ] 集成测试
   - [ ] 性能测试

2. [ ] 文档完善
   - [ ] API文档
   - [ ] 使用说明
   - [ ] 开发指南

## 下一步行动计划
1. 确认具体监控指标列表
2. 讨论数据采集实现方案
3. 设计CLI接口
4. 实现原型验证

## CLI接口设计

### CPU监控命令设计
```bash
# 基本命令结构
pymonitor cpu [options]

# 参数选项
--interval, -i    # 数据刷新间隔（秒），默认2秒
--count, -n       # 采集次数，默认持续运行
--format, -f      # 输出格式 (json/text)，默认text
--temp            # 是否显示温度信息，默认False
--per-core        # 是否显示每个核心的详细信息，默认False
--no-color        # 禁用颜色输出，默认启用颜色
```

示例用法：
```bash
# 获取基本CPU信息
pymonitor cpu

# 每1秒刷新一次，显示所有核心信息
pymonitor cpu -i 1 --per-core

# 采集10次数据，输出为JSON格式
pymonitor cpu -n 10 -f json

# 显示包含温度的详细信息
pymonitor cpu --temp --per-core
```

### 数据输出格式示例
```json
{
    "timestamp": "2025-10-19T10:30:45",
    "cpu_info": {
        "model": "Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz",
        "physical_cores": 6,
        "logical_cores": 12,
        "total_usage": 23.5,
        "frequency": {
            "current": 2600,
            "min": 800,
            "max": 4500
        },
        "temperature": 45.2,
        "load_avg": [1.25, 1.12, 0.97],
        "cores": [
            {
                "id": 0,
                "usage": 15.2,
                "frequency": 2400,
                "temperature": 44.1
            },
            // ... 其他核心信息
        ]
    }
}
```

## 当前实现总结

### 1. 项目结构

#### 1.1 目录结构
```
pymonitor/                # 项目根目录
├── docs/                # 文档目录
├── pymonitor/                 # 源代码目录
│   ├── collectors/     # 数据采集器
│   │   └── cpu.py     # CPU信息采集
│   ├── models/        # 数据模型
│   │   └── cpu.py    # CPU数据结构
│   ├── utils/         # 工具函数
│   └── cli/           # 命令行接口
├── tests/              # 测试代码
├── examples/           # 使用示例
└── pyproject.toml     # 项目配置
```

#### 1.2 关键组件说明

1. collectors/ - 数据采集器
   - 负责从系统获取原始数据
   - 实现数据的预处理和格式化
   - 提供统一的数据采集接口

2. models/ - 数据模型
   - 定义数据结构和类型
   - 实现数据的序列化和反序列化
   - 提供数据验证和转换方法

3. utils/ - 通用工具
   - 系统命令执行封装
   - 数据格式转换
   - 错误处理工具

4. cli/ - 命令行接口
   - 参数解析和验证
   - 输出格式化
   - 交互式功能

### 2. 组件设计

#### 2.1 数据采集层 (collectors/)
1. 基础采集器接口
   ```python
   class BaseCollector:
       """采集器基类，定义通用接口"""
       def collect(self) -> Any:
           """采集数据"""
           raise NotImplementedError
   ```

2. CPU采集器实现
   ```python
   class CPUCollector(BaseCollector):
       """CPU信息采集器"""
       def collect(self) -> CPUInfo:
           # 实现CPU数据采集
           pass
   ```

#### 2.2 数据模型层 (models/)
1. 基础模型接口
   ```python
   class BaseModel:
       """数据模型基类"""
       def to_dict(self) -> dict:
           """转换为字典格式"""
           pass

       def to_json(self) -> str:
           """转换为JSON格式"""
           pass
   ```

2. CPU数据模型
   ```python
   @dataclass
   class CPUInfo(BaseModel):
       # CPU信息字段定义
       pass
   ```

#### 2.3 工具层 (utils/)
1. 命令执行工具
   ```python
   class CommandExecutor:
       """系统命令执行器"""
       def execute(self, command: str) -> str:
           # 执行系统命令
           pass
   ```

2. 数据转换工具
   ```python
   class DataConverter:
       """数据格式转换工具"""
       def convert_frequency(self, value: int) -> int:
           # 转换频率单位
           pass
   ```

#### 2.4 命令行接口 (cli/)
1. 参数定义
   ```python
   class MonitorOptions:
       """监控参数选项"""
       interval: int = 2
       count: Optional[int] = None
       format: str = "text"
   ```

2. 命令实现
   ```python
   class CPUCommand:
       """CPU监控命令"""
       def run(self, options: MonitorOptions):
           # 实现命令逻辑
           pass
   ```

### 3. 数据采集实现
1. CPU基本信息
   - 型号：`/proc/cpuinfo` 中的 "model name"
   - 物理核心数：通过 "physical id" 统计
   - 逻辑核心数：统计 `/sys/devices/system/cpu/cpu[0-9]*` 目录数量

2. CPU频率信息
   - 当前频率：`/sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq`
   - 最大频率：`/sys/devices/system/cpu/cpu*/cpufreq/scaling_max_freq`
   - 最小频率：`/sys/devices/system/cpu/cpu*/cpufreq/scaling_min_freq`
   - 单位转换：文件中的值除以1000转为MHz

3. CPU使用率计算
   - 数据来源：`/proc/stat`
   - 计算方式：基于两次采样的差值
   - 计算公式：(1 - idle差值/total差值) * 100%
   - 更新频率：默认2秒

4. CPU温度获取
   - 主要方式：使用lm-sensors（需要安装包）
   - 备选方式：读取系统文件
     - `/sys/class/thermal/thermal_zone*/temp`
     - `/sys/class/hwmon/hwmon*/temp*_input`
   - 温度值处理：系统文件中的值需要除以1000转为摄氏度

5. 系统负载
   - 数据来源：`/proc/loadavg`
   - 获取1分钟、5分钟、15分钟的负载值

#### 2.2 数据模型设计
1. CPUCoreInfo（单核信息）
   ```python
   @dataclass
   class CPUCoreInfo:
       id: int              # 核心ID
       usage: float         # 使用率
       frequency: int       # 频率(MHz)
       temperature: float   # 温度(可选)
   ```

2. CPUFrequencyInfo（频率信息）
   ```python
   @dataclass
   class CPUFrequencyInfo:
       current: int        # 当前频率(MHz)
       min: int           # 最小频率(MHz)
       max: int           # 最大频率(MHz)
   ```

3. CPUInfo（整体信息）
   ```python
   @dataclass
   class CPUInfo:
       timestamp: datetime          # 采集时间戳
       model: str                  # CPU型号
       physical_cores: int         # 物理核心数
       logical_cores: int          # 逻辑核心数
       total_usage: float         # 总体使用率
       frequency: CPUFrequencyInfo # 频率信息
       temperature: float         # 温度(可选)
       load_avg: List[float]      # 系统负载
       cores: List[CPUCoreInfo]   # 各核心信息
   ```

### 3. 待优化事项
1. [ ] 完善错误处理机制
2. [ ] 优化温度获取方式（解析sensors输出）
3. [ ] 添加数据持久化功能
4. [ ] 实现命令行接口
5. [ ] 添加单元测试
6. [ ] 添加日志记录
7. [ ] 优化数据更新机制
8. [ ] 支持不同的输出格式（JSON/文本）

### 4. 使用示例
```python
collector = CPUCollector()
cpu_info = collector.collect()
print(f"CPU使用率: {cpu_info.total_usage}%")
print(f"当前频率: {cpu_info.frequency.current}MHz")
```

## 问题记录
在这里记录讨论过程中的问题和决策。

---