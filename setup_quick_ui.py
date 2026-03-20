#!/usr/bin/env python
"""Setup script to activate all quick UI enhancements."""

import shutil
import sys
from pathlib import Path

def setup():
    """Setup and activate all UI enhancements."""
    project_root = Path(__file__).parent
    ui_dir = project_root / "src" / "ui_layer"
    
    print("\n" + "="*70)
    print(" 医学影像标注工具 - 快速版UI增强激活器")
    print("="*70)
    
    try:
        # Step 1: 读取新的main_window
        main_new = ui_dir / "main_window_new.py"
        if not main_new.exists():
            print("[ERROR] main_window_new.py not found!")
            return False
        
        with open(main_new, 'r', encoding='utf-8') as f:
            new_content = f.read()
        
        print("\n[1/5] ✓ 已加载新的主窗口模块")
        
        # Step 2: 备份旧文件
        old_main = ui_dir / "main_window.py"
        if old_main.exists():
            backup = ui_dir / "main_window_backup.py"
            shutil.copy2(old_main, backup)
            print("[2/5] ✓ 已备份原始文件")
        
        # Step 3: 写入新文件
        with open(old_main, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("[3/5] ✓ 已应用新主窗口 (包含所有增强功能)")
        
        # Step 4: 删除临时文件
        main_new.unlink()
        print("[4/5] ✓ 已清理临时文件")
        
        # Step 5: 验证启动器
        launch_py = project_root / "launch.py"
        if launch_py.exists():
            with open(launch_py, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if "DarkTheme" in content and "apply_theme" in content:
                print("[5/5] ✓ 深色主题已应用到启动器")
            else:
                print("[5/5] ⚠ 启动器需要重启才能应用主题")
        
        print("\n" + "="*70)
        print(" ✨ 快速版UI增强激活成功!")
        print("="*70)
        
        print("\n📋 新增功能:")
        print("   ✅ 现代深色主题 (专业医学设计)")
        print("   ✅ 3视图同步显示 (轴向/冠状/矢状)")
        print("   ✅ 切片导航控制 (快速浏览影像)")
        print("   ✅ 实时图像统计面板")
        print("   ✅ 撤销/重做功能")
        
        print("\n🚀 现在启动应用:")
        print("   命令: .\\venv\\Scripts\\python launch.py")
        
        print("\n" + "="*70 + "\n")
        return True
        
    except Exception as e:
        print(f"\n[ERROR] 激活失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = setup()
    sys.exit(0 if success else 1)
