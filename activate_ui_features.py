"""Script to activate the enhanced UI features."""

import os
import shutil
from pathlib import Path

project_root = Path(__file__).parent
ui_dir = project_root / "src" / "ui_layer"

print("[*] Activating Enhanced UI Features...")

# Backup old main_window.py
old_main = ui_dir / "main_window.py"
backup = ui_dir / "main_window_backup.py"

if old_main.exists():
    shutil.copy(old_main, backup)
    print(f"[OK] Backed up original: {backup.name}")

# Copy new main_window over old one
new_main = ui_dir / "main_window_new.py"
if new_main.exists():
    shutil.copy(new_main, old_main)
    print(f"[OK] Activated enhanced main_window.py")

# Also update launch.py to apply dark theme
launch_py = project_root / "launch.py"
if launch_py.exists():
    with open(launch_py, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if theme is already applied
    if "DarkTheme" not in content:
        # Add theme import and application
        new_content = content.replace(
            "from src.ui_layer.main_window import MainWindow",
            "from src.ui_layer.main_window import MainWindow\n    from src.ui_layer.theme import DarkTheme"
        ).replace(
            "app = QApplication(sys.argv)",
            "app = QApplication(sys.argv)\n    DarkTheme.apply_theme(app)"
        )
        
        with open(launch_py, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("[OK] Dark theme applied to launcher")

print("[OK] All enhanced UI features activated!")
print("[*] New features:")
print("    ✓ Modern dark theme")
print("    ✓ Multi-view display (3D anatomical views)")
print("    ✓ Slice navigation controls")
print("    ✓ Real-time image statistics")
print("    ✓ Undo/Redo functionality")
print("\nRun: python launch.py")
