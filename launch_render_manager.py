"""
MotionBuilder Render Manager Tool Launcher
Execute this script in MotionBuilder Python console to launch the tool.
"""

try:
    # Import and launch the tool
    from render_manager_tool import show_render_manager
    
    # Show the tool
    window = show_render_manager()
    
    print("✓ Render Manager Tool launched successfully!")
    print("✓ Features: Job/Shot management, Drag-drop, Context menus, Properties panel")
    print("✓ Ready for production rendering workflow")
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("💡 Make sure all required files are in the same directory:")
    print("   - render_manager_models.py")
    print("   - render_manager_tool.py") 
    print("   - render_manager_ui.py")
    print("💡 Also ensure Qt.py or PySide2 is available in MotionBuilder")
    
except Exception as e:
    print(f"❌ Error launching Render Manager: {e}")
    print("💡 Check MotionBuilder console for detailed error information")
    
    # Try to import individual modules for debugging
    try:
        import render_manager_models
        print("✓ Models module OK")
    except Exception as me:
        print(f"❌ Models error: {me}")
    
    try:
        import render_manager_tool
        print("✓ Tool module OK")
    except Exception as te:
        print(f"❌ Tool error: {te}")
    
    try:
        import render_manager_ui
        print("✓ UI module OK")
    except Exception as ue:
        print(f"❌ UI error: {ue}")

# Entry point usage example
"""
To use this script in MotionBuilder:

1. Copy all render manager files to a directory
2. In MotionBuilder Python console, execute:
   exec(open('path/to/launch_render_manager.py').read())

Or alternatively:
   import sys
   sys.path.append('path/to/render/manager/files')
   exec(open('launch_render_manager.py').read())
"""