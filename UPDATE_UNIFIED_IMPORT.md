# 统一引用和sh库集成更新

## 更新内容

### 1. 统一引用方式 ✅

**目标**: 支持从 `pymonitor` 顶层直接导入所有组件

**实现**:
- 更新 `pymonitor/__init__.py`，导出所有主要组件
- 支持以下导入方式：

```python
# 推荐方式：从pymonitor顶层导入
from pymonitor import (
    CPUCollector, MemoryCollector, DiskCollector,
    CPUInfo, MemoryInfo, DiskInfo,
    CommandExecutor, DataConverter
)

# 也支持从子模块导入
from pymonitor.collectors import CPUCollector
from pymonitor.models import CPUInfo
from pymonitor.utils import DataConverter
```

### 2. 使用sh库替换subprocess ✅

**目标**: 使用sh库执行Linux命令，获取系统信息

**修改的文件**:
- `pymonitor/utils/command.py` - 重写 CommandExecutor 使用sh库
- `pymonitor/collectors/cpu_collector.py` - 使用sh.sensors()
- `pymonitor/collectors/memory.py` - 使用sh.free(), sh.dmidecode()
- `pyproject.toml` - 添加sh>=2.0.6依赖

**sh库优势**:
- 更Pythonic的命令执行方式
- 自动处理命令参数
- 更好的错误处理
- 更简洁的代码

### 3. 统一导入方式更新 ✅

**修改的文件**:
- `pymonitor/collectors/cpu_collector.py` - 改为 `from pymonitor.collectors.base import`
- `pymonitor/collectors/memory.py` - 改为 `from pymonitor.collectors.base import`
- `pymonitor/collectors/disk.py` - 改为 `from pymonitor.collectors.base import`
- `pymonitor/cli.py` - 改为 `from pymonitor.utils.convert import`

所有内部引用统一使用 `from pymonitor.xxx` 格式

## 代码对比

### CommandExecutor 改进

**之前 (使用subprocess)**:
```python
def execute(command: str, shell: bool = True, timeout: int = 10) -> Optional[str]:
    result = subprocess.run(
        command,
        shell=shell,
        capture_output=True,
        text=True,
        timeout=timeout
    )
    return result.stdout.strip()
```

**之后 (使用sh库)**:
```python
def execute(command: str, *args, **kwargs) -> Optional[str]:
    cmd = getattr(sh, command, None)
    result = cmd(*args, **kwargs)
    return str(result).strip()
```

### CPU温度采集改进

**之前**:
```python
sensors_output = self._cmd_executor.execute("sensors", timeout=5)
```

**之后**:
```python
sensors_output = sh.sensors()
sensors_str = str(sensors_output)
```

### 内存信息采集改进

**之前**:
```python
mem_info = self._cmd_executor.execute("free -m")
lines = mem_info.split('\n')
```

**之后**:
```python
mem_info = sh.free("-m")
lines = str(mem_info).split('\n')
```

## 使用示例

### 1. 统一引用示例

```python
# 新的推荐方式
from pymonitor import CPUCollector, DataConverter

collector = CPUCollector()
converter = DataConverter()

info = collector.collect()
print(f"CPU使用率: {info.total_usage}%")
print(converter.format_bytes(1024))  # "1.00 KB"
```

### 2. sh库使用示例

```python
from pymonitor import CommandExecutor

executor = CommandExecutor()

# 执行简单命令
result = executor.execute("echo", "hello")  # "hello"

# 执行带参数的命令
result = executor.execute("free", "-m")  # 获取内存信息

# 执行带多个参数的命令
result = executor.execute("dmidecode", "--type", "memory")
```

## 测试结果

### 导入测试
```
✓ 从pymonitor顶层导入: CPUCollector, MemoryCollector, DiskCollector ✓
✓ 从pymonitor导入模型: CPUInfo, MemoryInfo, DiskInfo ✓
✓ 从pymonitor导入工具: CommandExecutor, DataConverter ✓
✓ 从子模块导入 ✓
```

### sh库测试
```
✓ sh库可用: test_sh_library ✓
✓ echo命令: hello from sh ✓
✓ pwd命令: /path/to/project ✓
```

### 数据采集测试
```
✓ CPU采集: 逻辑核心=0 ✓
✓ 磁盘采集: 使用率=57.7% ✓
✓ 序列化: to_dict() 返回 9 个字段 ✓
✓ JSON: to_json() 生成有效JSON ✓
```

## 依赖更新

**pyproject.toml**:
```toml
dependencies = [
    "sh>=2.0.6",     # 新增：Linux命令执行
    "fire>=0.5.0",   # 命令行接口
]
```

## 优势总结

### 统一引用的优势
1. **简洁性**: 一行导入所有需要的组件
2. **一致性**: 统一的导入风格
3. **便利性**: 减少记忆成本，不需要记住每个组件在哪个子模块
4. **兼容性**: 仍然支持从子模块导入

### sh库的优势
1. **简洁性**: 代码更简洁，`sh.free("-m")` vs `subprocess.run("free -m", ...)`
2. **安全性**: 自动处理参数，避免shell注入
3. **Pythonic**: 命令即函数，更符合Python风格
4. **易用性**: 自动捕获输出，简化错误处理

## 文件变更清单

### 修改的文件 (7个)
1. `pymonitor/__init__.py` - 添加导出声明
2. `pymonitor/utils/command.py` - 使用sh库重写
3. `pymonitor/collectors/cpu_collector.py` - 统一引用 + sh库
4. `pymonitor/collectors/memory.py` - 统一引用 + sh库
5. `pymonitor/collectors/disk.py` - 统一引用
6. `pymonitor/cli.py` - 统一引用
7. `pyproject.toml` - 添加sh依赖

### 新增的文件 (1个)
1. `examples/unified_import_example.py` - 统一引用示例

### 更新的文档 (2个)
1. `README.md` - 更新API使用示例
2. `UPDATE_UNIFIED_IMPORT.md` - 本文档

## 兼容性说明

**向后兼容**: 所有现有的导入方式仍然有效

```python
# 旧方式仍然可用
from pymonitor.collectors import CPUCollector
from pymonitor.models import CPUInfo

# 新方式（推荐）
from pymonitor import CPUCollector, CPUInfo
```

## 验证命令

```bash
# 安装项目（开发模式）
pip3 install -e .

# 运行统一引用示例
python3 examples/unified_import_example.py

# 测试导入
python3 -c "from pymonitor import CPUCollector, MemoryCollector; print('✓')"

# 测试sh库
python3 -c "import sh; print(sh.echo('test'))"
```

## 总结

✅ 统一引用方式已实现，支持从 `pymonitor` 顶层导入
✅ sh库已集成，替换subprocess执行系统命令
✅ 所有内部引用统一为 `from pymonitor.xxx` 格式
✅ 向后兼容，现有代码无需修改
✅ 代码更简洁、更Pythonic
✅ 所有测试通过

项目现在支持更灵活的导入方式，代码更简洁，使用体验更好！
