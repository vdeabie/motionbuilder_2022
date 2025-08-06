# Render Manager Tool for Autodesk MotionBuilder 2022

A professional Digital Content Creation (DCC) render queue management system designed for Autodesk MotionBuilder 2022. This tool mimics industry-standard render queue management systems found in software like Maya Batch Render and 3ds Max Render Queue.

## Features

### Core Architecture
- **Model-View-Controller (MVC)** pattern
- **Singleton** application pattern ensuring single instance
- **Dark theme** UI matching professional DCC standards
- **Professional styling** with distinct button colors (Green: #38a169, Red: #e53e3e, Blue: #4299e1)

### Main Interface
- **Split Layout**: 50/50 split between Queue Management (left) and Properties Panel (right)
- **Toolbar**: Add Job, Remove, Move Up/Down actions
- **Status Bar**: Real-time status updates and queue statistics
- **Progress Bar**: Visual feedback during rendering

### Render Queue Management
- **Tree View**: Hierarchical display of jobs and shots
- **Visual States**: Color-coded status indicators
  - Green: Active Jobs
  - Gray: Inactive Jobs  
  - Gray with border: Active Shots
  - Red: Inactive Shots
  - Light Gray: Parent-Disabled Shots
- **Checkboxes**: Enable/disable individual jobs and shots
- **Information Display**: Output paths, frame ranges, camera settings

### Advanced Interactions
- **Drag-and-Drop**: Reorder jobs and shots within hierarchy
- **Context Menus**: Right-click for Add Shot, Rename, Delete, Cut/Copy/Paste
- **Inline Editing**: Direct name editing in tree view
- **Cut State Visualization**: Dashed borders and reduced opacity for cut items

### Properties Panel
- **Dynamic Forms**: Job-specific and Shot-specific property editors
- **Two-Way Data Binding**: Real-time updates between UI and data model
- **Validation**: Path validation and format checking

#### Job Properties
- **Job Info**: Name and output directory with browse dialog
- **Output Format**: Movie File/Image Sequence with format selection (MP4/MOV/AVI/PNG/JPEG)
- **Camera Settings**: Camera selection, resolution control, display mode
- **HUD Overlay**: Configurable overlay settings
- **Composition Output**: Sequential stitch or individual files

#### Shot Properties  
- **Shot Details**: Take selection and shot naming
- **Filename Patterns**: Hierarchical naming with live preview
- **Time Range**: Full range or custom frame ranges
- **Output Path**: Override paths with subfolder options
- **Camera Overrides**: Per-shot camera setting overrides

### MotionBuilder Integration
- **Scene Data**: Automatic loading of takes and cameras
- **Take Management**: Switch between scene takes
- **Camera Control**: Set active cameras for rendering
- **Frame Range**: Control timeline and render ranges
- **Render Execution**: Native MotionBuilder rendering pipeline

## Installation

### Requirements
- Autodesk MotionBuilder 2022
- Python (included with MotionBuilder)
- Qt.py or PySide2 (for UI framework)

### Files
- `render_manager_models.py` - Data models (RenderJob, RenderShot, RenderManager)
- `render_manager_tool.py` - Main tool launcher and MotionBuilder integration
- `render_manager_ui.py` - UI components (Main Window, Tree Widget, Properties Panel)
- `test_render_manager.py` - Standalone test script

## Usage

### In MotionBuilder
```python
# Execute in MotionBuilder Python console
exec(open('render_manager_tool.py').read())
```

### Standalone Testing
```bash
python test_render_manager.py
```

### Basic Workflow
1. **Launch Tool**: Execute the script in MotionBuilder
2. **Default Job**: Tool creates "All Takes" job with shots for each scene take
3. **Configure Jobs**: Set output directories, formats, and camera settings
4. **Configure Shots**: Adjust frame ranges, filename patterns, and overrides
5. **Enable/Disable**: Use checkboxes to control what gets rendered
6. **Start Rendering**: Click "Start Render Queue" button

### Advanced Features
- **Copy/Paste**: Duplicate jobs or shots with Ctrl+C/Ctrl+V or right-click menu
- **Reordering**: Drag items to reorder or move shots between jobs
- **Batch Operations**: Select multiple items for bulk operations
- **Path Validation**: Visual feedback for invalid output paths

## Data Model

### RenderJob
```python
class RenderJob:
    - id: str (UUID)
    - name: str
    - enabled: bool
    - shots: List[RenderShot]
    - output_directory: str
    - output_type: str ("Movie File" | "Image Sequence")
    - format_selection: str ("MP4"|"MOV"|"AVI"|"PNG"|"JPEG")
    - camera_name: str
    - resolution_mode: str ("Get From Camera" | "Manual")
    - resolution_width/height: int
    - display_mode: str ("Shaded"|"Textured"|"Wireframe")
    # ... additional properties
```

### RenderShot
```python
class RenderShot:
    - id: str (UUID)
    - name: str
    - enabled: bool
    - take_name: str
    - use_filename_pattern: bool
    - start_frame/end_frame: int
    - override_output_path: bool
    - override_camera_settings: bool
    # ... additional properties
```

## Architecture Details

### MVC Pattern
- **Model**: Pure Python classes storing data (`render_manager_models.py`)
- **View**: Qt-based UI components displaying data (`render_manager_ui.py`) 
- **Controller**: Methods connecting user actions to data updates

### Singleton Pattern
- Ensures only one instance of the tool is open
- Proper parenting within MotionBuilder environment
- Clean resource management

### MotionBuilder Integration
- `pyfbsdk` module for scene interaction
- Take and camera enumeration
- Render pipeline integration
- Timeline control

## Customization

### Adding New Properties
1. Add property to data model class
2. Include in `to_dict()` and `from_dict()` methods
3. Add UI control in properties panel
4. Connect to two-way data binding

### Extending File Formats
1. Update format lists in UI components
2. Add format handling in render execution
3. Update validation logic

### Custom Render Pipeline
1. Extend `MotionBuilderIntegration` class
2. Override render methods
3. Add custom render options to data model

## Troubleshooting

### Common Issues
- **Import Errors**: Ensure Qt.py or PySide2 is available
- **MotionBuilder Integration**: Check pyfbsdk availability
- **Path Issues**: Verify output directory permissions
- **Render Failures**: Check camera and take validity

### Debug Mode
Set environment variable for detailed logging:
```bash
export RENDER_MANAGER_DEBUG=1
```

### Standalone Testing
Use `test_render_manager.py` to test UI without MotionBuilder:
- Mock data for takes and cameras
- Simulated render operations
- Full UI functionality testing

## License

Professional DCC Tool - Internal Use

## Version History

### v1.0 (Current)
- Initial release with full feature set
- MVC architecture implementation
- Complete MotionBuilder integration
- Professional dark theme UI
- Drag-drop functionality
- Context menu system
- Cut/copy/paste operations
- Advanced properties panel
- Render queue execution

## Support

For technical support or feature requests, please contact the DCC Tools team.

---

*Designed for professional animation studios, game development, VFX houses, architectural visualization, and film/TV production workflows.*