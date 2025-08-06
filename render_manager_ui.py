"""
Render Manager UI - Main Window and Interface Components
"""

import os
from typing import Optional, List, Any

try:
    from Qt import QtWidgets, QtCore, QtGui
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore, QtGui
    except ImportError:
        print("Error: Neither Qt.py nor PySide2 could be imported.")
        raise

from render_manager_models import RenderManager, RenderJob, RenderShot
from render_manager_tool import (
    get_scene_cameras, get_scene_takes, create_default_job_from_takes,
    MotionBuilderIntegration
)


class RenderTreeWidget(QtWidgets.QTreeWidget):
    """Custom tree widget for render queue management with drag-drop and context menu."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setup_tree()
        self.setup_drag_drop()
    
    def setup_tree(self):
        """Setup tree widget properties and styling."""
        self.setHeaderLabels(["Queue", "Info"])
        self.setAlternatingRowColors(False)
        self.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.setDragDropMode(QtWidgets.QAbstractItemView.InternalMove)
        self.setDefaultDropAction(QtCore.Qt.MoveAction)
        
        # Dark theme styling
        self.setStyleSheet("""
            QTreeWidget {
                background-color: #1a202c;
                color: #e2e8f0;
                border: 1px solid #4a5568;
                outline: none;
            }
            QTreeWidget::item {
                padding: 4px;
                border-bottom: 1px solid #2d3748;
            }
            QTreeWidget::item:selected {
                background-color: transparent;
                border: 2px inset white;
            }
            QTreeWidget::item:hover {
                background-color: #2d3748;
            }
            QTreeWidget::branch:has-siblings:!adjoins-item {
                border-image: url(none);
            }
            QTreeWidget::branch:has-siblings:adjoins-item {
                border-image: url(none);
            }
            QTreeWidget::branch:!has-children:!has-siblings:adjoins-item {
                border-image: url(none);
            }
        """)
        
        # Connect signals
        self.itemSelectionChanged.connect(self.on_selection_changed)
        self.itemChanged.connect(self.on_item_changed)
    
    def setup_drag_drop(self):
        """Setup drag and drop functionality."""
        self.setAcceptDrops(True)
        self.setDragEnabled(True)
    
    def populate_tree(self, render_manager: RenderManager):
        """Populate tree with render jobs and shots."""
        self.clear()
        
        for job in render_manager.jobs:
            job_item = self._create_job_item(job)
            self.addTopLevelItem(job_item)
            
            for shot in job.shots:
                shot_item = self._create_shot_item(shot, job)
                job_item.addChild(shot_item)
            
            job_item.setExpanded(True)
        
        # Update visual states for all items
        self.update_all_visuals(render_manager)
    
    def _create_job_item(self, job: RenderJob) -> QtWidgets.QTreeWidgetItem:
        """Create a tree item for a render job."""
        item = QtWidgets.QTreeWidgetItem()
        item.setText(0, f"📁 {job.name}")
        
        # Info column
        info_parts = []
        if job.output_directory:
            info_parts.append(f"📂 {os.path.basename(job.output_directory)}")
        info_parts.append(f"🎬 {len(job.shots)} shots")
        if job.camera_name:
            info_parts.append(f"📹 {job.camera_name}")
        
        item.setText(1, " | ".join(info_parts))
        
        # Set checkable and data
        item.setFlags(item.flags() | QtCore.Qt.ItemIsUserCheckable)
        item.setCheckState(0, QtCore.Qt.Checked if job.enabled else QtCore.Qt.Unchecked)
        item.setData(0, QtCore.Qt.UserRole, job)
        
        return item
    
    def _create_shot_item(self, shot: RenderShot, job: RenderJob) -> QtWidgets.QTreeWidgetItem:
        """Create a tree item for a render shot."""
        item = QtWidgets.QTreeWidgetItem()
        item.setText(0, f"🎬 {shot.name}")
        
        # Info column
        info_parts = []
        if shot.take_name:
            info_parts.append(f"🎭 {shot.take_name}")
        
        frame_range = f"{shot.start_frame}-{shot.end_frame}"
        if not shot.use_full_time_range:
            frame_range = f"⏱️ {frame_range}"
        info_parts.append(frame_range)
        
        if shot.override_output_path and shot.subfolder:
            info_parts.append(f"📁 {shot.subfolder}")
        
        item.setText(1, " | ".join(info_parts))
        
        # Set checkable and data
        item.setFlags(item.flags() | QtCore.Qt.ItemIsUserCheckable)
        item.setCheckState(0, QtCore.Qt.Checked if shot.enabled else QtCore.Qt.Unchecked)
        item.setData(0, QtCore.Qt.UserRole, shot)
        
        return item
    
    def update_all_visuals(self, render_manager: RenderManager):
        """Update visual state for all items."""
        for i in range(self.topLevelItemCount()):
            job_item = self.topLevelItem(i)
            job = job_item.data(0, QtCore.Qt.UserRole)
            self.update_node_visuals(job_item, job, render_manager)
            
            for j in range(job_item.childCount()):
                shot_item = job_item.child(j)
                shot = shot_item.data(0, QtCore.Qt.UserRole)
                self.update_node_visuals(shot_item, shot, render_manager, job)
    
    def update_node_visuals(self, item: QtWidgets.QTreeWidgetItem, data_obj: Any, 
                           render_manager: RenderManager, parent_job: Optional[RenderJob] = None):
        """Update visual state of a tree item based on data object status."""
        if isinstance(data_obj, RenderJob):
            if data_obj.enabled:
                # Green for active jobs
                item.setBackground(0, QtGui.QBrush(QtGui.QColor(56, 161, 105, 100)))
                item.setBackground(1, QtGui.QBrush(QtGui.QColor(56, 161, 105, 100)))
            else:
                # Gray for inactive jobs
                item.setBackground(0, QtGui.QBrush(QtGui.QColor(128, 128, 128, 100)))
                item.setBackground(1, QtGui.QBrush(QtGui.QColor(128, 128, 128, 100)))
        
        elif isinstance(data_obj, RenderShot):
            parent_enabled = parent_job.enabled if parent_job else True
            
            if not parent_enabled:
                # Light gray for parent-disabled shots
                item.setBackground(0, QtGui.QBrush(QtGui.QColor(200, 200, 200, 100)))
                item.setBackground(1, QtGui.QBrush(QtGui.QColor(200, 200, 200, 100)))
            elif data_obj.enabled:
                # Gray with border for active shots
                item.setBackground(0, QtGui.QBrush(QtGui.QColor(128, 128, 128, 100)))
                item.setBackground(1, QtGui.QBrush(QtGui.QColor(128, 128, 128, 100)))
            else:
                # Red for inactive shots
                item.setBackground(0, QtGui.QBrush(QtGui.QColor(229, 62, 62, 100)))
                item.setBackground(1, QtGui.QBrush(QtGui.QColor(229, 62, 62, 100)))
        
        # Handle cut state visualization
        if render_manager.is_cut(data_obj.id):
            # Add dashed border effect for cut items
            item.setForeground(0, QtGui.QBrush(QtGui.QColor(255, 255, 255, 128)))
            item.setForeground(1, QtGui.QBrush(QtGui.QColor(255, 255, 255, 128)))
    
    def on_selection_changed(self):
        """Handle selection changes in the tree."""
        if self.parent_window:
            selected_items = self.selectedItems()
            if selected_items:
                selected_item = selected_items[0]
                data_obj = selected_item.data(0, QtCore.Qt.UserRole)
                self.parent_window.properties_panel.display_properties(data_obj)
            else:
                self.parent_window.properties_panel.display_properties(None)
    
    def on_item_changed(self, item: QtWidgets.QTreeWidgetItem, column: int):
        """Handle item checkbox state changes."""
        if column == 0:  # Only handle checkbox changes in first column
            data_obj = item.data(0, QtCore.Qt.UserRole)
            if data_obj:
                new_enabled = item.checkState(0) == QtCore.Qt.Checked
                data_obj.enabled = new_enabled
                
                # Update visuals for this item and children
                if self.parent_window:
                    self.update_all_visuals(self.parent_window.render_manager)
                    self.parent_window.update_status_bar()
    
    def contextMenuEvent(self, event):
        """Handle right-click context menu."""
        item = self.itemAt(event.pos())
        if not item:
            return
        
        data_obj = item.data(0, QtCore.Qt.UserRole)
        menu = QtWidgets.QMenu(self)
        
        if isinstance(data_obj, RenderJob):
            # Job context menu
            add_shot_action = menu.addAction("Add Shot")
            add_shot_action.triggered.connect(lambda: self.add_shot_to_job(data_obj))
            menu.addSeparator()
        
        # Common actions
        rename_action = menu.addAction("Rename")
        rename_action.triggered.connect(lambda: self.rename_item(item))
        
        menu.addSeparator()
        copy_action = menu.addAction("Copy")
        copy_action.triggered.connect(lambda: self.copy_items([data_obj]))
        
        cut_action = menu.addAction("Cut")
        cut_action.triggered.connect(lambda: self.cut_items([data_obj]))
        
        paste_action = menu.addAction("Paste")
        paste_action.triggered.connect(lambda: self.paste_items(data_obj))
        
        menu.addSeparator()
        delete_action = menu.addAction("Delete")
        delete_action.triggered.connect(lambda: self.delete_item(data_obj))
        
        menu.exec_(event.globalPos())
    
    def add_shot_to_job(self, job: RenderJob):
        """Add a new shot to a job."""
        if self.parent_window:
            self.parent_window.add_shot_to_job(job)
    
    def rename_item(self, item: QtWidgets.QTreeWidgetItem):
        """Start inline editing for item rename."""
        self.editItem(item, 0)
    
    def copy_items(self, items: List[Any]):
        """Copy items to clipboard."""
        if self.parent_window:
            self.parent_window.render_manager.copy_items(items)
    
    def cut_items(self, items: List[Any]):
        """Cut items."""
        if self.parent_window:
            item_ids = [item.id for item in items]
            self.parent_window.render_manager.cut_items(item_ids)
            self.update_all_visuals(self.parent_window.render_manager)
    
    def paste_items(self, target_obj: Any):
        """Paste items."""
        if self.parent_window:
            if isinstance(target_obj, RenderJob):
                self.parent_window.render_manager.paste_items(target_obj)
            else:
                self.parent_window.render_manager.paste_items()
            self.parent_window.refresh_tree()
    
    def delete_item(self, data_obj: Any):
        """Delete an item."""
        if self.parent_window:
            self.parent_window.delete_selected_item(data_obj)


class PropertiesPanel(QtWidgets.QWidget):
    """Properties panel for editing render job and shot properties."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.current_object = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the properties panel UI."""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Header
        self.title_label = QtWidgets.QLabel("Properties")
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #e2e8f0;
                padding: 5px;
                background-color: #2d3748;
                border-radius: 4px;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(self.title_label)
        
        # Scroll area for properties
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #1a202c;
                border: 1px solid #4a5568;
                border-radius: 4px;
            }
        """)
        
        self.properties_widget = QtWidgets.QWidget()
        self.properties_layout = QtWidgets.QVBoxLayout(self.properties_widget)
        self.scroll_area.setWidget(self.properties_widget)
        
        layout.addWidget(self.scroll_area)
    
    def display_properties(self, data_object: Any):
        """Display properties for the selected object."""
        self.current_object = data_object
        
        # Clear existing widgets
        self.clear_properties()
        
        if data_object is None:
            self.title_label.setText("Properties - No Selection")
            return
        
        if isinstance(data_object, RenderJob):
            self.title_label.setText(f"Job Properties - {data_object.name}")
            self._populate_job_form(data_object)
        elif isinstance(data_object, RenderShot):
            self.title_label.setText(f"Shot Properties - {data_object.name}")
            self._populate_shot_form(data_object)
    
    def clear_properties(self):
        """Clear all property widgets."""
        while self.properties_layout.count():
            child = self.properties_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
    
    def _populate_job_form(self, job: RenderJob):
        """Populate form for render job properties."""
        form_layout = QtWidgets.QFormLayout()
        
        # Job Name
        name_edit = QtWidgets.QLineEdit(job.name)
        name_edit.textChanged.connect(lambda text: setattr(job, 'name', text))
        name_edit.textChanged.connect(self._on_job_property_changed)
        form_layout.addRow("Job Name:", name_edit)
        
        # Output Directory
        output_layout = QtWidgets.QHBoxLayout()
        self.output_path_edit = QtWidgets.QLineEdit()
        self.output_path_edit.setReadOnly(True)
        self._update_output_path_display(job)
        
        browse_btn = QtWidgets.QPushButton("Browse...")
        browse_btn.clicked.connect(lambda: self._browse_output_directory(job))
        
        output_layout.addWidget(self.output_path_edit)
        output_layout.addWidget(browse_btn)
        form_layout.addRow("Output Directory:", output_layout)
        
        # Output Type
        output_type_combo = QtWidgets.QComboBox()
        output_type_combo.addItems(["Movie File", "Image Sequence"])
        output_type_combo.setCurrentText(job.output_type)
        output_type_combo.currentTextChanged.connect(lambda text: setattr(job, 'output_type', text))
        form_layout.addRow("Output Type:", output_type_combo)
        
        # Format Selection
        format_combo = QtWidgets.QComboBox()
        if job.output_type == "Movie File":
            format_combo.addItems(["MP4", "MOV", "AVI"])
        else:
            format_combo.addItems(["PNG", "JPEG"])
        format_combo.setCurrentText(job.format_selection)
        format_combo.currentTextChanged.connect(lambda text: setattr(job, 'format_selection', text))
        form_layout.addRow("Format:", format_combo)
        
        # Camera Settings section
        camera_group = QtWidgets.QGroupBox("Camera Settings")
        camera_layout = QtWidgets.QFormLayout(camera_group)
        
        # Camera Selection
        camera_combo = QtWidgets.QComboBox()
        cameras = get_scene_cameras()
        camera_combo.addItems(cameras)
        if job.camera_name in cameras:
            camera_combo.setCurrentText(job.camera_name)
        camera_combo.currentTextChanged.connect(lambda text: setattr(job, 'camera_name', text))
        camera_layout.addRow("Camera:", camera_combo)
        
        # Resolution Control
        resolution_combo = QtWidgets.QComboBox()
        resolution_combo.addItems(["Get From Camera", "Manual"])
        resolution_combo.setCurrentText(job.resolution_mode)
        resolution_combo.currentTextChanged.connect(lambda text: setattr(job, 'resolution_mode', text))
        camera_layout.addRow("Resolution:", resolution_combo)
        
        # Manual resolution inputs
        res_layout = QtWidgets.QHBoxLayout()
        width_spin = QtWidgets.QSpinBox()
        width_spin.setRange(1, 8192)
        width_spin.setValue(job.resolution_width)
        width_spin.valueChanged.connect(lambda val: setattr(job, 'resolution_width', val))
        
        height_spin = QtWidgets.QSpinBox()
        height_spin.setRange(1, 8192)
        height_spin.setValue(job.resolution_height)
        height_spin.valueChanged.connect(lambda val: setattr(job, 'resolution_height', val))
        
        res_layout.addWidget(width_spin)
        res_layout.addWidget(QtWidgets.QLabel("x"))
        res_layout.addWidget(height_spin)
        camera_layout.addRow("Manual Size:", res_layout)
        
        # Display Mode
        display_combo = QtWidgets.QComboBox()
        display_combo.addItems(["Shaded", "Textured", "Wireframe"])
        display_combo.setCurrentText(job.display_mode)
        display_combo.currentTextChanged.connect(lambda text: setattr(job, 'display_mode', text))
        camera_layout.addRow("Display Mode:", display_combo)
        
        # Add the camera group to main layout
        self.properties_layout.addWidget(camera_group)
        
        # Add form to layout
        form_widget = QtWidgets.QWidget()
        form_widget.setLayout(form_layout)
        self.properties_layout.addWidget(form_widget)
        
        # Add stretch to push everything to top
        self.properties_layout.addStretch()
    
    def _populate_shot_form(self, shot: RenderShot):
        """Populate form for render shot properties."""
        form_layout = QtWidgets.QFormLayout()
        
        # Take Selection
        take_combo = QtWidgets.QComboBox()
        takes = get_scene_takes()
        take_names = [take["name"] for take in takes]
        take_combo.addItems(take_names)
        if shot.take_name in take_names:
            take_combo.setCurrentText(shot.take_name)
        take_combo.currentTextChanged.connect(lambda text: setattr(shot, 'take_name', text))
        form_layout.addRow("Take:", take_combo)
        
        # Shot Name
        name_edit = QtWidgets.QLineEdit(shot.name)
        name_edit.textChanged.connect(lambda text: setattr(shot, 'name', text))
        name_edit.textChanged.connect(self._on_shot_property_changed)
        form_layout.addRow("Shot Name:", name_edit)
        
        # Filename Pattern Settings
        pattern_group = QtWidgets.QGroupBox("Filename Pattern")
        pattern_layout = QtWidgets.QFormLayout(pattern_group)
        
        pattern_check = QtWidgets.QCheckBox("Use Filename Pattern")
        pattern_check.setChecked(shot.use_filename_pattern)
        pattern_check.toggled.connect(lambda checked: setattr(shot, 'use_filename_pattern', checked))
        pattern_layout.addRow(pattern_check)
        
        # Pattern options
        camera_name_check = QtWidgets.QCheckBox("Include Camera Name")
        camera_name_check.setChecked(shot.pattern_camera_name)
        camera_name_check.toggled.connect(lambda checked: setattr(shot, 'pattern_camera_name', checked))
        pattern_layout.addRow(camera_name_check)
        
        date_check = QtWidgets.QCheckBox("Include Date")
        date_check.setChecked(shot.pattern_date)
        date_check.toggled.connect(lambda checked: setattr(shot, 'pattern_date', checked))
        pattern_layout.addRow(date_check)
        
        custom_text_edit = QtWidgets.QLineEdit(shot.pattern_custom_text)
        custom_text_edit.textChanged.connect(lambda text: setattr(shot, 'pattern_custom_text', text))
        pattern_layout.addRow("Custom Text:", custom_text_edit)
        
        suffix_edit = QtWidgets.QLineEdit(shot.custom_suffix)
        suffix_edit.textChanged.connect(lambda text: setattr(shot, 'custom_suffix', text))
        pattern_layout.addRow("Custom Suffix:", suffix_edit)
        
        # Filename preview
        self.filename_preview = QtWidgets.QLabel()
        self.filename_preview.setStyleSheet("color: #38a169; font-style: italic;")
        self._update_filename_preview(shot)
        pattern_layout.addRow("Preview:", self.filename_preview)
        
        # Time Range Controls
        time_group = QtWidgets.QGroupBox("Time Range")
        time_layout = QtWidgets.QFormLayout(time_group)
        
        full_range_check = QtWidgets.QCheckBox("Use Full Time Range")
        full_range_check.setChecked(shot.use_full_time_range)
        full_range_check.toggled.connect(lambda checked: setattr(shot, 'use_full_time_range', checked))
        time_layout.addRow(full_range_check)
        
        # Frame range
        frame_layout = QtWidgets.QHBoxLayout()
        start_spin = QtWidgets.QSpinBox()
        start_spin.setRange(1, 99999)
        start_spin.setValue(shot.start_frame)
        start_spin.valueChanged.connect(lambda val: setattr(shot, 'start_frame', val))
        
        end_spin = QtWidgets.QSpinBox()
        end_spin.setRange(1, 99999)
        end_spin.setValue(shot.end_frame)
        end_spin.valueChanged.connect(lambda val: setattr(shot, 'end_frame', val))
        
        frame_layout.addWidget(start_spin)
        frame_layout.addWidget(QtWidgets.QLabel("to"))
        frame_layout.addWidget(end_spin)
        time_layout.addRow("Frame Range:", frame_layout)
        
        # Add groups to main layout
        self.properties_layout.addWidget(pattern_group)
        self.properties_layout.addWidget(time_group)
        
        # Add form to layout
        form_widget = QtWidgets.QWidget()
        form_widget.setLayout(form_layout)
        self.properties_layout.addWidget(form_widget)
        
        # Add stretch to push everything to top
        self.properties_layout.addStretch()
    
    def _update_output_path_display(self, job: RenderJob):
        """Update the output path display."""
        if job.output_directory:
            self.output_path_edit.setText(job.output_directory)
            self.output_path_edit.setStyleSheet("QLineEdit { color: #e2e8f0; }")
        else:
            self.output_path_edit.setText("NONE")
            self.output_path_edit.setStyleSheet("QLineEdit { color: #e53e3e; font-weight: bold; font-style: italic; }")
    
    def _browse_output_directory(self, job: RenderJob):
        """Browse for output directory."""
        directory = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Select Output Directory", job.output_directory or ""
        )
        if directory:
            job.output_directory = directory
            job.update_shot_inherited_paths()
            self._update_output_path_display(job)
            if self.parent_window:
                self.parent_window.refresh_tree()
    
    def _update_filename_preview(self, shot: RenderShot):
        """Update the filename preview label."""
        if hasattr(self, 'filename_preview'):
            preview = shot.get_filename_preview("JobName", "Camera")
            self.filename_preview.setText(preview)
    
    def _on_job_property_changed(self):
        """Handle job property changes."""
        if self.parent_window:
            self.parent_window.refresh_tree()
    
    def _on_shot_property_changed(self):
        """Handle shot property changes."""
        if self.parent_window:
            self.parent_window.refresh_tree()
            if hasattr(self, 'filename_preview') and self.current_object:
                self._update_filename_preview(self.current_object)


class RenderManagerWindow(QtWidgets.QMainWindow):
    """Main render manager window."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.render_manager = RenderManager()
        self.setup_ui()
        self.setup_toolbar()
        self.setup_status_bar()
    
    def setup_ui(self):
        """Setup the main UI."""
        self.setWindowTitle("Render Manager Tool - V1.0")
        self.setMinimumSize(800, 600)
        self.resize(1200, 800)
        
        # Dark theme styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a202c;
                color: #e2e8f0;
            }
            QSplitter::handle {
                background-color: #4a5568;
                width: 3px;
            }
            QSplitter::handle:pressed {
                background-color: #718096;
            }
        """)
        
        # Central widget with splitter
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QtWidgets.QVBoxLayout(central_widget)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Main splitter
        self.splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        
        # Left panel - Render Tree
        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        
        # Tree widget
        self.render_tree = RenderTreeWidget(self)
        left_layout.addWidget(self.render_tree)
        
        # Queue statistics
        self.stats_label = QtWidgets.QLabel("📁 0 Jobs 🎬 0 Shots ✓ 0 Enabled")
        self.stats_label.setStyleSheet("""
            QLabel {
                background-color: #2d3748;
                color: #e2e8f0;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
        """)
        left_layout.addWidget(self.stats_label)
        
        # Progress bar
        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #2d3748;
                border: 1px solid #4a5568;
                border-radius: 4px;
                text-align: center;
                color: #e2e8f0;
            }
            QProgressBar::chunk {
                background-color: #38a169;
                border-radius: 3px;
            }
        """)
        left_layout.addWidget(self.progress_bar)
        
        # Render queue button
        self.render_button = QtWidgets.QPushButton("🎬 Start Render Queue")
        self.render_button.setStyleSheet("""
            QPushButton {
                background-color: #38a169;
                color: white;
                border: none;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #2f855a;
            }
            QPushButton:pressed {
                background-color: #276749;
            }
        """)
        self.render_button.clicked.connect(self.start_render_queue)
        left_layout.addWidget(self.render_button)
        
        # Right panel - Properties
        self.properties_panel = PropertiesPanel(self)
        
        # Add panels to splitter
        self.splitter.addWidget(left_panel)
        self.splitter.addWidget(self.properties_panel)
        self.splitter.setSizes([400, 400])
        
        layout.addWidget(self.splitter)
    
    def setup_toolbar(self):
        """Setup the toolbar with actions."""
        toolbar = self.addToolBar("Main")
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #2d3748;
                border: 1px solid #4a5568;
                spacing: 3px;
                padding: 4px;
            }
            QToolButton {
                background-color: #4a5568;
                color: #e2e8f0;
                border: 1px solid #718096;
                border-radius: 4px;
                padding: 6px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: #718096;
            }
            QToolButton:pressed {
                background-color: #2d3748;
            }
        """)
        
        # Add Job action
        add_job_action = QtWidgets.QAction("+ Add Render Job", self)
        add_job_action.triggered.connect(self.add_render_job)
        toolbar.addAction(add_job_action)
        
        # Remove Selected action
        remove_action = QtWidgets.QAction("- Remove Selected", self)
        remove_action.triggered.connect(self.remove_selected)
        toolbar.addAction(remove_action)
        
        toolbar.addSeparator()
        
        # Move Up action
        move_up_action = QtWidgets.QAction("↑ Move Up", self)
        move_up_action.triggered.connect(self.move_selected_up)
        toolbar.addAction(move_up_action)
        
        # Move Down action
        move_down_action = QtWidgets.QAction("↓ Move Down", self)
        move_down_action.triggered.connect(self.move_selected_down)
        toolbar.addAction(move_down_action)
    
    def setup_status_bar(self):
        """Setup the status bar."""
        self.status_bar = self.statusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #2d3748;
                color: #e2e8f0;
                border-top: 1px solid #4a5568;
            }
        """)
        self.status_bar.showMessage("Ready.")
    
    def initialize_default_data(self):
        """Initialize with default data from scene."""
        try:
            default_job = create_default_job_from_takes()
            self.render_manager.add_job(default_job)
            self.refresh_tree()
            self.update_status_bar()
        except Exception as e:
            print(f"Error initializing default data: {e}")
    
    def refresh_tree(self):
        """Refresh the render tree display."""
        self.render_tree.populate_tree(self.render_manager)
        self.update_status_bar()
    
    def update_status_bar(self):
        """Update status bar and statistics."""
        stats = self.render_manager.get_statistics()
        stats_text = f"📁 {stats['total_jobs']} Jobs 🎬 {stats['total_shots']} Shots ✓ {stats['enabled_shots']} Enabled"
        self.stats_label.setText(stats_text)
    
    def add_render_job(self):
        """Add a new render job."""
        job = RenderJob("New Render Job")
        cameras = get_scene_cameras()
        if cameras:
            job.camera_name = cameras[0]
        self.render_manager.add_job(job)
        self.refresh_tree()
    
    def add_shot_to_job(self, job: RenderJob):
        """Add a new shot to a job."""
        shot = RenderShot("New Shot")
        job.add_shot(shot)
        self.refresh_tree()
    
    def remove_selected(self):
        """Remove the selected item."""
        selected_items = self.render_tree.selectedItems()
        if not selected_items:
            return
        
        item = selected_items[0]
        data_obj = item.data(0, QtCore.Qt.UserRole)
        self.delete_selected_item(data_obj)
    
    def delete_selected_item(self, data_obj: Any):
        """Delete a specific item."""
        if isinstance(data_obj, RenderJob):
            self.render_manager.remove_job(data_obj.id)
        elif isinstance(data_obj, RenderShot):
            # Find the parent job and remove the shot
            for job in self.render_manager.jobs:
                if job.remove_shot(data_obj.id):
                    break
        self.refresh_tree()
    
    def move_selected_up(self):
        """Move selected item up."""
        selected_items = self.render_tree.selectedItems()
        if not selected_items:
            return
        
        item = selected_items[0]
        data_obj = item.data(0, QtCore.Qt.UserRole)
        
        if isinstance(data_obj, RenderJob):
            self.render_manager.move_job_up(data_obj.id)
        elif isinstance(data_obj, RenderShot):
            # Find parent job and move shot up
            for job in self.render_manager.jobs:
                if job.move_shot_up(data_obj.id):
                    break
        
        self.refresh_tree()
    
    def move_selected_down(self):
        """Move selected item down."""
        selected_items = self.render_tree.selectedItems()
        if not selected_items:
            return
        
        item = selected_items[0]
        data_obj = item.data(0, QtCore.Qt.UserRole)
        
        if isinstance(data_obj, RenderJob):
            self.render_manager.move_job_down(data_obj.id)
        elif isinstance(data_obj, RenderShot):
            # Find parent job and move shot down
            for job in self.render_manager.jobs:
                if job.move_shot_down(data_obj.id):
                    break
        
        self.refresh_tree()
    
    def start_render_queue(self):
        """Start rendering the queue."""
        enabled_shots = self.render_manager.get_all_enabled_shots()
        if not enabled_shots:
            QtWidgets.QMessageBox.warning(self, "Warning", "No enabled shots to render!")
            return
        
        # Show progress bar
        self.progress_bar.setVisible(True)
        self.progress_bar.setMaximum(len(enabled_shots))
        self.progress_bar.setValue(0)
        
        # Start rendering
        for i, (job, shot) in enumerate(enabled_shots):
            self.status_bar.showMessage(f"Rendering: {job.name} - {shot.name}")
            QtWidgets.QApplication.processEvents()
            
            success = self._render_shot(job, shot)
            if not success:
                QtWidgets.QMessageBox.critical(self, "Error", f"Failed to render: {job.name} - {shot.name}")
                break
            
            self.progress_bar.setValue(i + 1)
            QtWidgets.QApplication.processEvents()
        
        # Hide progress bar and update status
        self.progress_bar.setVisible(False)
        self.status_bar.showMessage("Render queue completed.")
        QtWidgets.QMessageBox.information(self, "Complete", "Render queue completed successfully!")
    
    def _render_shot(self, job: RenderJob, shot: RenderShot) -> bool:
        """Render a single shot."""
        try:
            # Set take
            if shot.take_name:
                MotionBuilderIntegration.set_current_take(shot.take_name)
            
            # Set camera
            camera_name = shot.override_camera_name if shot.override_camera_settings else job.camera_name
            if camera_name:
                MotionBuilderIntegration.set_current_camera(camera_name)
            
            # Set frame range
            if not shot.use_full_time_range:
                MotionBuilderIntegration.set_frame_range(shot.start_frame, shot.end_frame)
            
            # Determine output path
            output_dir = shot.subfolder if shot.override_output_path else job.output_directory
            if not output_dir:
                output_dir = "/tmp"  # Fallback
            
            filename = shot.get_filename_preview(job.name, camera_name)
            output_path = os.path.join(output_dir, f"{filename}.{job.format_selection.lower()}")
            
            # Start render
            return MotionBuilderIntegration.start_render(output_path, job.format_selection)
            
        except Exception as e:
            print(f"Error rendering shot: {e}")
            return False