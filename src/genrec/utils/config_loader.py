import yaml
import os
from pathlib import Path
from dotenv import load_dotenv

# 1. 自动加载 .env 文件 (如果存在)
# load_dotenv 会查找当前目录及父目录中的 .env
load_dotenv()

def get_project_root() -> Path:
    """
    通过寻找标志性文件自动定位项目根目录
    优先级:
    1. 环境变量 GENREC_ROOT
    2. 向上寻找包含 .env, .git, 或 requirements.txt 的文件夹
    """
    if "GENREC_ROOT" in os.environ:
        return Path(os.environ["GENREC_ROOT"]).resolve()
    
    current_path = Path(__file__).resolve()
    
    # 向上寻找包含标志性文件的目录
    for parent in current_path.parents:
        if (parent / ".env").exists() or \
           (parent / ".git").exists() or \
           (parent / "requirements.txt").exists():
            return parent
            
    # 如果都找不到，回退到基于当前文件结构的硬编码位置 (作为最后的兜底)
    # src/genrec/utils/config_loader.py -> ../../../ -> root
    return current_path.parent.parent.parent.parent

PROJECT_ROOT = get_project_root()

def load_config(config_path=None):
    """加载 YAML 配置，并自动解析相对路径"""
    
    # 默认配置路径也基于 PROJECT_ROOT
    if config_path is None:
        config_path = PROJECT_ROOT / "configs" / "base.yaml"
    else:
        config_path = Path(config_path)
        
    if not config_path.exists():
        # 尝试相对于根目录查找
        alt_path = PROJECT_ROOT / config_path
        if alt_path.exists():
            config_path = alt_path
        else:
            raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
        
    # 2. 动态解析路径配置 (将相对路径转换为绝对路径)
    # 这样代码中拿到的一定是绝对路径，无论在哪里运行
    if "paths" in config:
        for key, rel_path in config["paths"].items():
            # 假设 config 中的路径是相对于项目根目录的
            abs_path = (PROJECT_ROOT / rel_path).resolve()
            config["paths"][key] = str(abs_path)

    # 允许环境变量覆盖 Redis 端口
    if "GENREC_REDIS_PORT" in os.environ:
        try:
            config["redis"]["port"] = int(os.environ["GENREC_REDIS_PORT"])
        except ValueError:
            pass
            
    return config

# Global config instance
config = load_config()
print(config)
