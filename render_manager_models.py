"""
Render Manager Data Models
Model classes for the MVC architecture pattern.
Contains RenderJob and RenderShot classes with all data properties.
"""

import uuid
from typing import List, Optional, Dict, Any


class RenderShot:
    """Data model for individual render shots within a job."""
    
    def __init__(self, name: str = "New Shot", take_name: str = ""):
        self.id: str = str(uuid.uuid4())
        self.name: str = name
        self.enabled: bool = True
        
        # Shot Details
        self.take_name: str = take_name
        
        # Filename Pattern Settings
        self.use_filename_pattern: bool = False
        self.pattern_camera_name: bool = False
        self.pattern_date: bool = False
        self.pattern_custom_text: str = ""
        self.custom_suffix: str = ""
        
        # Time Range Controls
        self.use_full_time_range: bool = True
        self.start_frame: int = 1
        self.end_frame: int = 100
        
        # Output Path Management
        self.override_output_path: bool = False
        self.subfolder: str = ""
        self.inherited_path: str = ""
        
        # Audio File Integration
        self.audio_file: str = ""
        
        # Camera Settings Override
        self.override_camera_settings: bool = False
        self.override_camera_name: str = ""
        self.override_resolution_mode: str = "Get From Camera"  # "Get From Camera" or "Manual"
        self.override_resolution_width: int = 1920
        self.override_resolution_height: int = 1080
        self.override_display_mode: str = "Textured"  # "Shaded", "Textured", "Wireframe"
    
    def get_filename_preview(self, base_name: str = "", camera_name: str = "") -> str:
        """Generate a preview of the filename based on current pattern settings."""
        if not self.use_filename_pattern:
            return f"{base_name}_{self.name}"
        
        parts = []
        if base_name:
            parts.append(base_name)
        
        if self.pattern_camera_name and camera_name:
            parts.append(camera_name)
        
        if self.pattern_date:
            import datetime
            parts.append(datetime.datetime.now().strftime("%Y%m%d"))
        
        if self.pattern_custom_text:
            parts.append(self.pattern_custom_text)
        
        parts.append(self.name)
        
        if self.custom_suffix:
            parts.append(self.custom_suffix)
        
        return "_".join(parts)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert shot to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'enabled': self.enabled,
            'take_name': self.take_name,
            'use_filename_pattern': self.use_filename_pattern,
            'pattern_camera_name': self.pattern_camera_name,
            'pattern_date': self.pattern_date,
            'pattern_custom_text': self.pattern_custom_text,
            'custom_suffix': self.custom_suffix,
            'use_full_time_range': self.use_full_time_range,
            'start_frame': self.start_frame,
            'end_frame': self.end_frame,
            'override_output_path': self.override_output_path,
            'subfolder': self.subfolder,
            'inherited_path': self.inherited_path,
            'audio_file': self.audio_file,
            'override_camera_settings': self.override_camera_settings,
            'override_camera_name': self.override_camera_name,
            'override_resolution_mode': self.override_resolution_mode,
            'override_resolution_width': self.override_resolution_width,
            'override_resolution_height': self.override_resolution_height,
            'override_display_mode': self.override_display_mode
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RenderShot':
        """Create shot from dictionary."""
        shot = cls()
        for key, value in data.items():
            if hasattr(shot, key):
                setattr(shot, key, value)
        return shot


class RenderJob:
    """Data model for render jobs containing multiple shots."""
    
    def __init__(self, name: str = "New Render Job"):
        self.id: str = str(uuid.uuid4())
        self.name: str = name
        self.enabled: bool = True
        self.shots: List[RenderShot] = []
        
        # Render Job Info
        self.output_directory: str = ""
        
        # Output Format Controls
        self.output_type: str = "Image Sequence"  # "Movie File" or "Image Sequence"
        self.format_selection: str = "PNG"  # "MP4", "MOV", "AVI", "PNG", "JPEG"
        
        # Camera Settings (formerly Render Context Settings)
        self.camera_name: str = ""
        self.resolution_mode: str = "Get From Camera"  # "Get From Camera" or "Manual"
        self.resolution_width: int = 1920
        self.resolution_height: int = 1080
        self.display_mode: str = "Textured"  # "Shaded", "Textured", "Wireframe"
        
        # HUD Overlay Configuration
        self.hud_enabled: bool = False
        self.hud_timecode: bool = False
        self.hud_frame_number: bool = False
        self.hud_camera_name: bool = False
        self.hud_custom_text: str = ""
        
        # Composition Output
        self.composition_mode: str = "Individual Files"  # "Sequential Stitch" or "Individual Files"
        self.final_output_filename: str = ""
        self.delete_intermediate_renders: bool = False
    
    def add_shot(self, shot: RenderShot) -> None:
        """Add a shot to this job."""
        self.shots.append(shot)
        shot.inherited_path = self.output_directory
    
    def remove_shot(self, shot_id: str) -> bool:
        """Remove a shot by ID. Returns True if found and removed."""
        for i, shot in enumerate(self.shots):
            if shot.id == shot_id:
                del self.shots[i]
                return True
        return False
    
    def get_shot_by_id(self, shot_id: str) -> Optional[RenderShot]:
        """Get a shot by ID."""
        for shot in self.shots:
            if shot.id == shot_id:
                return shot
        return None
    
    def move_shot_up(self, shot_id: str) -> bool:
        """Move shot up in the list. Returns True if moved."""
        for i, shot in enumerate(self.shots):
            if shot.id == shot_id and i > 0:
                self.shots[i], self.shots[i-1] = self.shots[i-1], self.shots[i]
                return True
        return False
    
    def move_shot_down(self, shot_id: str) -> bool:
        """Move shot down in the list. Returns True if moved."""
        for i, shot in enumerate(self.shots):
            if shot.id == shot_id and i < len(self.shots) - 1:
                self.shots[i], self.shots[i+1] = self.shots[i+1], self.shots[i]
                return True
        return False
    
    def get_enabled_shots(self) -> List[RenderShot]:
        """Get list of enabled shots."""
        if not self.enabled:
            return []
        return [shot for shot in self.shots if shot.enabled]
    
    def update_shot_inherited_paths(self) -> None:
        """Update inherited paths for all shots when output directory changes."""
        for shot in self.shots:
            if not shot.override_output_path:
                shot.inherited_path = self.output_directory
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert job to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'enabled': self.enabled,
            'output_directory': self.output_directory,
            'output_type': self.output_type,
            'format_selection': self.format_selection,
            'camera_name': self.camera_name,
            'resolution_mode': self.resolution_mode,
            'resolution_width': self.resolution_width,
            'resolution_height': self.resolution_height,
            'display_mode': self.display_mode,
            'hud_enabled': self.hud_enabled,
            'hud_timecode': self.hud_timecode,
            'hud_frame_number': self.hud_frame_number,
            'hud_camera_name': self.hud_camera_name,
            'hud_custom_text': self.hud_custom_text,
            'composition_mode': self.composition_mode,
            'final_output_filename': self.final_output_filename,
            'delete_intermediate_renders': self.delete_intermediate_renders,
            'shots': [shot.to_dict() for shot in self.shots]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RenderJob':
        """Create job from dictionary."""
        job = cls()
        shots_data = data.pop('shots', [])
        for key, value in data.items():
            if hasattr(job, key):
                setattr(job, key, value)
        
        # Recreate shots
        job.shots = [RenderShot.from_dict(shot_data) for shot_data in shots_data]
        job.update_shot_inherited_paths()
        return job


class RenderManager:
    """Main data manager for render jobs."""
    
    def __init__(self):
        self.jobs: List[RenderJob] = []
        self._clipboard: List[Dict[str, Any]] = []
        self._cut_items: List[str] = []  # Store IDs of cut items
    
    def add_job(self, job: RenderJob) -> None:
        """Add a job to the manager."""
        self.jobs.append(job)
    
    def remove_job(self, job_id: str) -> bool:
        """Remove a job by ID. Returns True if found and removed."""
        for i, job in enumerate(self.jobs):
            if job.id == job_id:
                del self.jobs[i]
                return True
        return False
    
    def get_job_by_id(self, job_id: str) -> Optional[RenderJob]:
        """Get a job by ID."""
        for job in self.jobs:
            if job.id == job_id:
                return job
        return None
    
    def move_job_up(self, job_id: str) -> bool:
        """Move job up in the list. Returns True if moved."""
        for i, job in enumerate(self.jobs):
            if job.id == job_id and i > 0:
                self.jobs[i], self.jobs[i-1] = self.jobs[i-1], self.jobs[i]
                return True
        return False
    
    def move_job_down(self, job_id: str) -> bool:
        """Move job down in the list. Returns True if moved."""
        for i, job in enumerate(self.jobs):
            if job.id == job_id and i < len(self.jobs) - 1:
                self.jobs[i], self.jobs[i+1] = self.jobs[i+1], self.jobs[i]
                return True
        return False
    
    def get_all_enabled_shots(self) -> List[tuple]:
        """Get all enabled shots across all jobs. Returns (job, shot) tuples."""
        enabled_shots = []
        for job in self.jobs:
            if job.enabled:
                for shot in job.shots:
                    if shot.enabled:
                        enabled_shots.append((job, shot))
        return enabled_shots
    
    def get_statistics(self) -> Dict[str, int]:
        """Get queue statistics."""
        total_jobs = len(self.jobs)
        total_shots = sum(len(job.shots) for job in self.jobs)
        enabled_jobs = len([job for job in self.jobs if job.enabled])
        enabled_shots = len(self.get_all_enabled_shots())
        
        return {
            'total_jobs': total_jobs,
            'total_shots': total_shots,
            'enabled_jobs': enabled_jobs,
            'enabled_shots': enabled_shots
        }
    
    def copy_items(self, items: List[Any]) -> None:
        """Copy items to clipboard."""
        self._clipboard = []
        for item in items:
            if isinstance(item, RenderJob):
                self._clipboard.append(('job', item.to_dict()))
            elif isinstance(item, RenderShot):
                self._clipboard.append(('shot', item.to_dict()))
    
    def cut_items(self, item_ids: List[str]) -> None:
        """Mark items as cut."""
        self._cut_items = item_ids
    
    def is_cut(self, item_id: str) -> bool:
        """Check if item is in cut state."""
        return item_id in self._cut_items
    
    def paste_items(self, target_job: Optional[RenderJob] = None) -> List[Any]:
        """Paste items from clipboard."""
        pasted_items = []
        for item_type, item_data in self._clipboard:
            if item_type == 'job':
                new_job = RenderJob.from_dict(item_data)
                new_job.id = str(uuid.uuid4())  # Generate new ID
                # Generate new IDs for all shots
                for shot in new_job.shots:
                    shot.id = str(uuid.uuid4())
                self.add_job(new_job)
                pasted_items.append(new_job)
            elif item_type == 'shot' and target_job:
                new_shot = RenderShot.from_dict(item_data)
                new_shot.id = str(uuid.uuid4())  # Generate new ID
                target_job.add_shot(new_shot)
                pasted_items.append(new_shot)
        
        # Clear cut items if they were cut
        if self._cut_items:
            self._cut_items = []
        
        return pasted_items