# 更新日志

## [0.1.0] - 2025-10-19

### 新增 ✨
- 统一引用方式：支持从 `pymonitor` 顶层直接导入所有组件
- sh库集成：使用sh库替换subprocess执行系统命令
- 完整的CLI接口：cpu, memory, disk, all命令
- 数据转换工具：DataConverter类提供格式化功能
- 命令执行工具：CommandExecutor类封装sh库
- 完整的测试套件：覆盖所有核心模块
- 使用示例：3个示例文件展示不同用法

### 改进 🚀
- 所有采集器正确继承BaseCollector
- 所有模型正确继承BaseModel并支持dataclass
- 统一内部引用为 `from pymonitor.xxx` 格式
- 改进BaseModel支持dataclass序列化
- 完善的错误处理和日志记录
- 支持多种磁盘设备类型检测

### 修复 🐛
- 修复缺失的 `__init__.py` 文件
- 修复导入方式不一致问题
- 修复CPU温度获取问题，实现sensors输出解析
- 修复Memory模型重复的to_dict实现
- 修复磁盘监控硬编码设备名问题
- 修复dataclass与BaseModel的兼容性问题

### 文档 📚
- 完整的README.md
- 修复总结文档FIXES.md
- 统一引用更新文档UPDATE_UNIFIED_IMPORT.md
- API使用示例
- 开发指南

## 核心特性

### 统一引用方式
```python
# 推荐：从pymonitor顶层导入
from pymonitor import CPUCollector, MemoryCollector, DiskCollector

# 也支持：从子模块导入（向后兼容）
from pymonitor.collectors import CPUCollector
```

### sh库集成
```python
# 使用sh库执行命令
import sh
result = sh.free("-m")

# 或通过CommandExecutor
from pymonitor import CommandExecutor
executor = CommandExecutor()
result = executor.execute("free", "-m")
```

### CLI命令
```bash
pymonitor cpu --interval=1 --per-core
pymonitor memory --format=json
pymonitor disk --interval=5
pymonitor all --no-color
```

## 技术栈
- Python 3.7+
- sh >= 2.0.6 (Linux命令执行)
- fire >= 0.5.0 (CLI接口)
- dataclasses (数据模型)
- pytest (测试框架)

## 项目结构
- 源代码文件: 15
- 测试文件: 4
- 示例文件: 3
- 文档文件: 5

## 兼容性
- ✅ 向后兼容：所有旧的导入方式仍然有效
- ✅ Python 3.7+
- ✅ Linux操作系统
- ⚠️  部分功能需要特定命令（sensors, dmidecode）
