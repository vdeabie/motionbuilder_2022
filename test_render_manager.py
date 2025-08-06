"""
Test script for Render Manager Tool
Can be run standalone for testing outside of MotionBuilder
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(__file__))

try:
    from Qt import QtWidgets, QtCore
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore
    except ImportError:
        print("Installing PySide2...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PySide2"])
        from PySide2 import QtWidgets, QtCore

from render_manager_tool import show_render_manager


def main():
    """Main function to run the render manager in standalone mode."""
    
    # Create QApplication if it doesn't exist
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Render Manager Tool")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("DCC Tools")
    
    # Apply dark theme style
    app.setStyle("Fusion")
    dark_palette = QtCore.QPalette()
    dark_palette.setColor(QtCore.QPalette.Window, QtCore.QColor(53, 53, 53))
    dark_palette.setColor(QtCore.QPalette.WindowText, QtCore.QColor(255, 255, 255))
    dark_palette.setColor(QtCore.QPalette.Base, QtCore.QColor(25, 25, 25))
    dark_palette.setColor(QtCore.QPalette.AlternateBase, QtCore.QColor(53, 53, 53))
    dark_palette.setColor(QtCore.QPalette.ToolTipBase, QtCore.QColor(0, 0, 0))
    dark_palette.setColor(QtCore.QPalette.ToolTipText, QtCore.QColor(255, 255, 255))
    dark_palette.setColor(QtCore.QPalette.Text, QtCore.QColor(255, 255, 255))
    dark_palette.setColor(QtCore.QPalette.Button, QtCore.QColor(53, 53, 53))
    dark_palette.setColor(QtCore.QPalette.ButtonText, QtCore.QColor(255, 255, 255))
    dark_palette.setColor(QtCore.QPalette.BrightText, QtCore.QColor(255, 0, 0))
    dark_palette.setColor(QtCore.QPalette.Link, QtCore.QColor(42, 130, 218))
    dark_palette.setColor(QtCore.QPalette.Highlight, QtCore.QColor(42, 130, 218))
    dark_palette.setColor(QtCore.QPalette.HighlightedText, QtCore.QColor(0, 0, 0))
    app.setPalette(dark_palette)
    
    # Show the render manager
    window = show_render_manager()
    
    # Make sure window is visible
    window.show()
    window.raise_()
    
    print("Render Manager Tool launched successfully!")
    print("Features available:")
    print("- Add/Remove render jobs and shots")
    print("- Drag and drop reordering")
    print("- Right-click context menus")
    print("- Properties panel with live editing")
    print("- Cut/Copy/Paste functionality")
    print("- Mock rendering simulation")
    print("\nRunning in standalone mode (without MotionBuilder)")
    
    # Run the application
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())