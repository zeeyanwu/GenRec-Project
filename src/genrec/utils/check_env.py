import sys
import os
import importlib
from pathlib import Path
from src.genrec.utils.config_loader import config

# 定义期望的数据文件
REQUIRED_FILES = {
    "interactions": "Electronics_5.json.gz",
    "metadata": "meta_Electronics.json.gz"
}

def check_python_version():
    """检查 Python 版本"""
    print(f"[CHECK] Python version: {sys.version.split()[0]}", end=" ")
    if sys.version_info >= (3, 8):
        print("✅")
        return True
    else:
        print("❌ (Require 3.8+)")
        return False

def check_imports():
    """检查核心库是否可导入"""
    required_packages = ["pyspark", "fastapi", "redis", "pydantic", "requests", "yaml", "dotenv"]
    all_pass = True
    print("[CHECK] Dependencies:")
    for pkg in required_packages:
        try:
            importlib.import_module(pkg)
            print(f"  - {pkg}: ✅")
        except ImportError:
            print(f"  - {pkg}: ❌ (Not installed)")
            all_pass = False
    return all_pass

def check_data_directory():
    """检查数据目录及原始文件"""
    from src.genrec.utils.config_loader import config
    
    # 直接使用 config 中已解析为绝对路径的 path
    raw_data_dir = Path(config["paths"]["raw"])
    
    print(f"[CHECK] Data Directory: {raw_data_dir}")
    if not raw_data_dir.exists():
        print(f"  - Directory does not exist: ❌")
        return False
    
    print("  - Directory exists: ✅")
    
    # 检查具体文件
    all_files_exist = True
    for key, filename in REQUIRED_FILES.items():
        file_path = raw_data_dir / filename
        if file_path.exists():
            size_mb = file_path.stat().st_size / (1024 * 1024)
            print(f"  - {filename}: ✅ ({size_mb:.2f} MB)")
        else:
            print(f"  - {filename}: ⚠️  (Missing - Please download to {raw_data_dir})")
            all_files_exist = False
            
    if not all_files_exist:
        print("\n[TIP] 请确保将 Amazon Electronics 5-core 数据集下载到 data/raw/ 目录。")
    
    return all_files_exist

def run_checks():
    from src.genrec.utils.config_loader import PROJECT_ROOT
    print("="*40)
    print("GenRec Environment Self-Check")
    print("="*40)
    print(f"Project Root: {PROJECT_ROOT}")
    
    v_ok = check_python_version()
    d_ok = check_imports()
    f_ok = check_data_directory()
    
    print("-" * 40)
    if v_ok and d_ok:
        if f_ok:
            print("Summary: All systems GO! 🚀")
            return 0
        else:
            print("Summary: Environment OK, but data files are missing. ⚠️")
            return 0
    else:
        print("Summary: Critical environment issues found. ❌")
        return 1

if __name__ == "__main__":
    sys.exit(run_checks())
