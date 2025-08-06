"""
Render Manager Tool - Main Entry Point
Singleton pattern implementation with MotionBuilder integration.
"""

import sys
from typing import Optional

try:
    from Qt import QtWidgets, QtCore
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore
    except ImportError:
        print("Error: Neither Qt.py nor PySide2 could be imported. Please install Qt.py or PySide2.")
        sys.exit(1)

# MotionBuilder SDK imports
try:
    from pyfbsdk import *
except ImportError:
    print("Warning: pyfbsdk not available. Running in standalone mode.")
    FBSystem = None
    FBApplication = None

from render_manager_models import RenderManager, RenderJob, RenderShot


def get_main_window():
    """Get the main MotionBuilder window for proper parenting."""
    if FBSystem is None:
        # Running outside MotionBuilder
        return None
    
    for widget in QtWidgets.QApplication.topLevelWidgets():
        if widget.inherits('QMainWindow'):
            return widget
    return None


def get_scene_cameras():
    """Get all cameras from the MotionBuilder scene."""
    cameras = []
    if FBSystem is None:
        # Return placeholder data when running outside MotionBuilder
        return ["Camera001", "Perspective", "Top", "Front", "Side"]
    
    try:
        scene = FBSystem().Scene
        for component in scene.Components:
            if isinstance(component, FBCamera):
                camera_name = component.Name
                # Clean up Producer camera names for better UX
                if "Producer Perspective" in camera_name:
                    camera_name = "Perspective"
                elif "Producer Top" in camera_name:
                    camera_name = "Top"
                elif "Producer Front" in camera_name:
                    camera_name = "Front"
                elif "Producer Side" in camera_name:
                    camera_name = "Side"
                cameras.append(camera_name)
    except Exception as e:
        print(f"Error getting cameras: {e}")
        cameras = ["Default Camera"]
    
    return cameras


def get_scene_takes():
    """Get all takes from the MotionBuilder scene."""
    takes = []
    if FBSystem is None:
        # Return placeholder data when running outside MotionBuilder
        return [
            {"name": "Take 001", "start": 1, "end": 100},
            {"name": "Take 002", "start": 1, "end": 120},
            {"name": "Take 003", "start": 1, "end": 80}
        ]
    
    try:
        scene = FBSystem().Scene
        for take in scene.Takes:
            take_info = {
                "name": take.Name,
                "start": int(take.LocalTimeSpan.GetStart().GetFrame()),
                "end": int(take.LocalTimeSpan.GetStop().GetFrame())
            }
            takes.append(take_info)
    except Exception as e:
        print(f"Error getting takes: {e}")
        takes = [{"name": "Default Take", "start": 1, "end": 100}]
    
    return takes


def create_default_job_from_takes():
    """Create a default 'All Takes' render job with shots for each take."""
    takes = get_scene_takes()
    cameras = get_scene_cameras()
    
    job = RenderJob("All Takes")
    job.camera_name = cameras[0] if cameras else "Default Camera"
    
    for take_info in takes:
        shot = RenderShot(take_info["name"], take_info["name"])
        shot.start_frame = take_info["start"]
        shot.end_frame = take_info["end"]
        shot.use_full_time_range = False  # Use custom range from take
        job.add_shot(shot)
    
    return job


class RenderManagerTool:
    """Singleton render manager tool."""
    
    _instance: Optional['RenderManagerWindow'] = None
    
    @classmethod
    def show(cls):
        """Show the render manager tool (singleton pattern)."""
        if cls._instance is None:
            # Import here to avoid circular imports
            from render_manager_ui import RenderManagerWindow
            
            parent = get_main_window()
            cls._instance = RenderManagerWindow(parent)
            
            # Initialize with default data
            cls._instance.initialize_default_data()
        
        cls._instance.show()
        cls._instance.raise_()
        cls._instance.activateWindow()
        return cls._instance
    
    @classmethod
    def close(cls):
        """Close the render manager tool."""
        if cls._instance is not None:
            cls._instance.close()
            cls._instance = None
    
    @classmethod
    def get_instance(cls):
        """Get the current instance (if any)."""
        return cls._instance


class MotionBuilderIntegration:
    """MotionBuilder specific integration functions."""
    
    @staticmethod
    def set_current_take(take_name: str) -> bool:
        """Set the current take in MotionBuilder."""
        if FBSystem is None:
            print(f"Would set take: {take_name}")
            return True
        
        try:
            scene = FBSystem().Scene
            for take in scene.Takes:
                if take.Name == take_name:
                    scene.CurrentTake = take
                    return True
            print(f"Take '{take_name}' not found")
            return False
        except Exception as e:
            print(f"Error setting take: {e}")
            return False
    
    @staticmethod
    def set_current_camera(camera_name: str) -> bool:
        """Set the current camera in MotionBuilder."""
        if FBSystem is None:
            print(f"Would set camera: {camera_name}")
            return True
        
        try:
            scene = FBSystem().Scene
            for component in scene.Components:
                if isinstance(component, FBCamera) and component.Name == camera_name:
                    # Set as current camera for viewer
                    FBSystem().Renderer.CurrentCamera = component
                    return True
            print(f"Camera '{camera_name}' not found")
            return False
        except Exception as e:
            print(f"Error setting camera: {e}")
            return False
    
    @staticmethod
    def set_frame_range(start_frame: int, end_frame: int) -> bool:
        """Set the frame range in MotionBuilder."""
        if FBSystem is None:
            print(f"Would set frame range: {start_frame}-{end_frame}")
            return True
        
        try:
            player = FBPlayerControl()
            start_time = FBTime(0, 0, 0, start_frame)
            end_time = FBTime(0, 0, 0, end_frame)
            
            player.LoopStart = start_time
            player.LoopStop = end_time
            player.ZoomToTimeSpan(FBTimeSpan(start_time, end_time))
            return True
        except Exception as e:
            print(f"Error setting frame range: {e}")
            return False
    
    @staticmethod
    def start_render(output_path: str, format_type: str = "PNG") -> bool:
        """Start rendering in MotionBuilder."""
        if FBSystem is None:
            print(f"Would render to: {output_path} as {format_type}")
            return True
        
        try:
            # Set render options
            render_options = FBVideoGrabber().GetOptions()
            render_options.OutputFileName = output_path
            
            # Set format based on type
            if format_type.upper() == "PNG":
                render_options.BitsPerPixel = FBVideoRenderDepth.FBVideoRender32Bits
                render_options.OutputFormat = FBVideoFormat.FBVideoFormatUncompressed
            elif format_type.upper() == "JPEG":
                render_options.BitsPerPixel = FBVideoRenderDepth.FBVideoRender24Bits
                render_options.OutputFormat = FBVideoFormat.FBVideoFormatUncompressed
            elif format_type.upper() in ["AVI", "MOV", "MP4"]:
                render_options.OutputFormat = FBVideoFormat.FBVideoFormatMPEG4
            
            # Start rendering
            grabber = FBVideoGrabber()
            grabber.SetOptions(render_options)
            
            # Use FileRender for better control
            app = FBApplication()
            if hasattr(app, 'FileRender'):
                return app.FileRender(output_path)
            else:
                # Fallback to video grabber
                return grabber.Start()
                
        except Exception as e:
            print(f"Error starting render: {e}")
            return False
    
    @staticmethod
    def get_current_frame() -> int:
        """Get the current frame in MotionBuilder."""
        if FBSystem is None:
            return 1
        
        try:
            player = FBPlayerControl()
            return int(player.GetTransportTime().GetFrame())
        except Exception as e:
            print(f"Error getting current frame: {e}")
            return 1


# Global functions for external access
def show_render_manager():
    """Global function to show the render manager."""
    return RenderManagerTool.show()


def close_render_manager():
    """Global function to close the render manager."""
    RenderManagerTool.close()


# Entry point for MotionBuilder
if __name__ == "__main__":
    # This allows the script to be run directly in MotionBuilder
    show_render_manager()