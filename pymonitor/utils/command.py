"""系统命令执行工具"""
import logging
from typing import Optional
import sh

logger = logging.getLogger(__name__)


class CommandExecutor:
    """系统命令执行器，使用sh库"""
    
    @staticmethod
    def execute(command: str, *args, **kwargs) -> Optional[str]:
        """
        执行系统命令
        
        Args:
            command: 要执行的命令名称
            *args: 命令参数
            **kwargs: sh库的关键字参数
            
        Returns:
            命令输出，失败返回None
        """
        try:
            # 获取命令对象
            cmd = getattr(sh, command, None)
            if cmd is None:
                logger.warning(f"Command '{command}' not found")
                return None
            
            # 执行命令
            result = cmd(*args, **kwargs)
            return str(result).strip()
        except sh.ErrorReturnCode as e:
            logger.warning(f"Command '{command}' failed with code {e.exit_code}: {e.stderr.decode()}")
            return None
        except sh.CommandNotFound:
            logger.debug(f"Command '{command}' not found in system")
            return None
        except Exception as e:
            logger.error(f"Failed to execute command '{command}': {e}")
            return None
    
    @staticmethod
    def read_file(path: str) -> Optional[str]:
        """
        读取文件内容
        
        Args:
            path: 文件路径
            
        Returns:
            文件内容，失败返回None
        """
        try:
            with open(path, 'r') as f:
                return f.read().strip()
        except Exception as e:
            logger.debug(f"Failed to read file '{path}': {e}")
            return None
