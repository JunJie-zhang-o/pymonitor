# PyMonitor

一个类似 htop/btop 的 Python 系统性能监控工具，专注于数据采集而不提供 UI 界面。

## 功能特性

- **CPU 监控**：使用率、频率、温度、负载
- **内存监控**：使用情况、类型、频率
- **磁盘监控**：空间使用、IO 速度
- **命令行接口**：使用 fire 库提供友好的 CLI
- **多种输出格式**：支持文本和 JSON 格式

## 安装

```bash
# 克隆仓库
git clone <repository-url>
cd pymonitor

# 安装依赖
pip install -e .

# 或安装开发依赖
pip install -e ".[dev]"
```

## 使用方法

### CPU 监控

```bash
# 基本用法 - 持续监控
pymonitor cpu

# 每1秒刷新一次，显示所有核心信息
pymonitor cpu --interval=1 --per-core

# 采集10次数据，输出为JSON格式
pymonitor cpu --count=10 --format=json

# 显示包含温度的详细信息
pymonitor cpu --temp --per-core
```

### 内存监控

```bash
# 监控内存使用情况
pymonitor memory

# JSON格式输出
pymonitor memory --format=json
```

### 磁盘监控

```bash
# 监控磁盘使用和IO
pymonitor disk

# 每5秒刷新一次
pymonitor disk --interval=5
```

### 监控所有信息

```bash
# 监控CPU、内存、磁盘
pymonitor all

# 禁用颜色输出
pymonitor all --no-color
```

## 项目结构

```
pymonitor/
├── pymonitor/              # 主源代码包
│   ├── collectors/        # 数据采集器
│   │   ├── base.py       # 基础采集器类
│   │   ├── cpu_collector.py
│   │   ├── memory.py
│   │   └── disk.py
│   ├── models/           # 数据模型
│   │   ├── base.py
│   │   ├── cpu_info.py
│   │   ├── memory.py
│   │   └── disk.py
│   ├── utils/            # 工具函数
│   │   ├── command.py
│   │   └── convert.py
│   └── cli.py            # 命令行接口
├── tests/                # 测试代码
├── examples/             # 使用示例
└── pyproject.toml        # 项目配置
```

## 开发

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_cpu.py

# 查看测试覆盖率
pytest --cov=pymonitor tests/
```

### 代码格式化

```bash
# 使用 black 格式化代码
black pymonitor/

# 使用 isort 排序导入
isort pymonitor/
```

## API 使用

除了命令行接口，也可以在 Python 代码中直接使用。

### 统一引用方式（推荐）

从 `pymonitor` 顶层直接导入所有组件：

```python
# 从pymonitor直接导入（推荐方式）
from pymonitor import (
    CPUCollector,
    MemoryCollector,
    DiskCollector,
    DataConverter
)

# CPU监控
cpu_collector = CPUCollector()
cpu_info = cpu_collector.collect()
print(f"CPU使用率: {cpu_info.total_usage}%")
print(f"当前频率: {cpu_info.frequency.current} MHz")

# 内存监控
memory_collector = MemoryCollector()
memory_info = memory_collector.collect()
print(f"内存使用: {memory_info.percentage}%")

# 磁盘监控
disk_collector = DiskCollector()
disk_info = disk_collector.collect()
print(f"磁盘使用: {disk_info.space.usage_percent}%")

# 数据转换
converter = DataConverter()
print(f"磁盘大小: {converter.format_bytes(disk_info.space.total_space)}")

# JSON输出
print(cpu_info.to_json(indent=2))
```

### 从子模块导入

也可以从子模块导入：

```python
from pymonitor.collectors import CPUCollector, MemoryCollector, DiskCollector
from pymonitor.models import CPUInfo, MemoryInfo, DiskInfo
from pymonitor.utils import CommandExecutor, DataConverter
```

## 系统要求

- Python 3.7+
- Linux 操作系统
- 部分功能需要特定命令：
  - `sensors` (lm-sensors) - CPU温度监控（可选）
  - `dmidecode` - 内存硬件信息（需要root权限，可选）

## 技术栈

- **sh** - Linux命令执行库
- **fire** - 命令行接口
- **dataclasses** - 数据模型
- **pytest** - 测试框架

## 数据采集方式

- 直接读取 `/proc/*` 文件系统
- 读取 `/sys/devices/` 设备信息
- 使用 **sh库** 执行系统命令（free, sensors, dmidecode等）
- 基于时间差值计算动态指标

## 许可证

[添加许可证信息]

## 贡献

欢迎提交 Issue 和 Pull Request！

## TODO

- [ ] 网络监控功能
- [ ] 进程监控功能
- [ ] 数据持久化
- [ ] 配置文件支持
- [ ] 更多输出格式（CSV, XML等）
- [ ] 性能优化
- [ ] Windows/macOS 支持

## 作者

[添加作者信息]
