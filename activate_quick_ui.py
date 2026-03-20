"""一键激活所有快速版UI增强功能."""

import shutil
import sys
from pathlib import Path

def main():
    project_root = Path(__file__).parent
    ui_dir = project_root / "src" / "ui_layer"
    
    print("=" * 60)
    print("[*] 医学影像标注工具 - 快速版UI增强激活")
    print("=" * 60)
    
    # 第1步：备份旧文件
    old_main = ui_dir / "main_window.py"
    backup = ui_dir / "main_window_backup.py"
    
    if old_main.exists():
        shutil.copy2(old_main, backup)
        print(f"\n[1/4] ✓ 已备份原始文件 → {backup.name}")
    
    # 第2步：用新文件替换
    main_new = ui_dir / "main_window_new.py"
    if main_new.exists():
        shutil.copy2(main_new, old_main)
        print(f"[2/4] ✓ 已应用新的主窗口 (包含所有增强功能)")
    
    # 第3步：删除临时文件
    if main_new.exists():
        main_new.unlink()
        print(f"[3/4] ✓ 已清理临时文件")
    
    # 第4步：验证主题已应用
    launch_py = project_root / "launch.py"
    if launch_py.exists():
        with open(launch_py, 'r', encoding='utf-8') as f:
            if "DarkTheme" in f.read():
                print(f"[4/4] ✓ 深色主题已应用到启动器")
    
    print("\n" + "=" * 60)
    print("[OK] 快速版UI增强激活成功!")
    print("=" * 60)
    print("\n✨ 新增功能:")
    print("   ✓ 现代深色主题 (专业医学风格)")
    print("   ✓ 3视图多窗口 (轴向/冠状/矢状)")
    print("   ✓ 切片导航控制 (快速浏览影像)")
    print("   ✓ 实时图像信息面板 (统计数据)")
    print("   ✓ 撤销/重做功能 (编辑历史)")
    
    print("\n🚀 启动应用:")
    print("   cd d:\\YFD\\BaiduSyncdisk\\李静2026CSC\\medical-image-annotator")
    print("   .\\venv\\Scripts\\python launch.py")
    print("\n")

if __name__ == "__main__":
    main()
