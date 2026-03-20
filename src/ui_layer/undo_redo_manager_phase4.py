"""Enhanced undo/redo manager with support for annotation operations."""

from typing import Any, Callable, List, Optional, Dict, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import numpy as np

from PyQt5.QtCore import QObject, pyqtSignal


class OperationType(Enum):
    """Types of operations that can be undone/redone."""
    IMAGE_WINDOW_LEVEL = "window_level"
    IMAGE_ZOOM = "zoom"
    IMAGE_PAN = "pan"
    SEGMENTATION_STROKE = "seg_stroke"
    SEGMENTATION_CLEAR = "seg_clear"
    SEGMENTATION_DELETE_LAYER = "seg_delete_layer"
    CLASSIFICATION_LABEL = "class_label"
    LANDMARK_POINT = "landmark_point"
    LANDMARK_DELETE = "landmark_delete"
    BATCH_OPERATION = "batch"


@dataclass
class UndoAction:
    """Represents a single undoable action."""
    operation_type: OperationType
    timestamp: datetime
    description: str
    undo_data: Dict[str, Any] = field(default_factory=dict)
    redo_data: Dict[str, Any] = field(default_factory=dict)
    callback_undo: Optional[Callable] = None
    callback_redo: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def execute_undo(self):
        """Execute the undo callback if provided."""
        if self.callback_undo:
            self.callback_undo(self.undo_data)

    def execute_redo(self):
        """Execute the redo callback if provided."""
        if self.callback_redo:
            self.callback_redo(self.redo_data)


@dataclass
class CompoundAction:
    """Groups multiple actions into a single undo/redo step (transaction)."""
    description: str
    actions: List[UndoAction] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)

    def add_action(self, action: UndoAction) -> None:
        """Add an action to the compound."""
        self.actions.append(action)

    def execute_undo(self) -> None:
        """Execute all actions in reverse order."""
        for action in reversed(self.actions):
            action.execute_undo()

    def execute_redo(self) -> None:
        """Execute all actions in forward order."""
        for action in self.actions:
            action.execute_redo()


class UndoRedoManager(QObject):
    """Enhanced undo/redo manager supporting image and annotation operations."""

    undo_available = pyqtSignal(bool)
    redo_available = pyqtSignal(bool)
    history_changed = pyqtSignal(list)
    operation_executed = pyqtSignal(str, OperationType)

    def __init__(self, max_stack_size: int = 100, parent=None):
        """Initialize the undo/redo manager."""
        super().__init__(parent)
        self.max_stack_size = max_stack_size
        self.undo_stack: List[UndoAction | CompoundAction] = []
        self.redo_stack: List[UndoAction | CompoundAction] = []
        self.current_compound: Optional[CompoundAction] = None
        self.is_executing = False

    def begin_compound(self, description: str) -> None:
        """Begin a compound (transaction) operation."""
        if self.current_compound is not None:
            raise RuntimeError("Nested compound operations not supported")
        self.current_compound = CompoundAction(description=description)

    def end_compound(self) -> None:
        """End the current compound operation and push to undo stack."""
        if self.current_compound is None:
            raise RuntimeError("No compound operation in progress")

        if len(self.current_compound.actions) > 0:
            self.undo_stack.append(self.current_compound)
            if len(self.undo_stack) > self.max_stack_size:
                self.undo_stack.pop(0)
            self.redo_stack.clear()
            self._update_signals(self.current_compound.description, OperationType.BATCH_OPERATION)

        self.current_compound = None

    def add_action(self,
                   operation_type: OperationType,
                   description: str,
                   undo_data: Dict[str, Any],
                   redo_data: Dict[str, Any],
                   callback_undo: Optional[Callable] = None,
                   callback_redo: Optional[Callable] = None,
                   metadata: Optional[Dict[str, Any]] = None) -> None:
        """Add an action to the undo stack."""
        action = UndoAction(
            operation_type=operation_type,
            timestamp=datetime.now(),
            description=description,
            undo_data=undo_data,
            redo_data=redo_data,
            callback_undo=callback_undo,
            callback_redo=callback_redo,
            metadata=metadata or {}
        )

        if self.current_compound is not None:
            self.current_compound.add_action(action)
        else:
            self.undo_stack.append(action)
            if len(self.undo_stack) > self.max_stack_size:
                self.undo_stack.pop(0)
            self.redo_stack.clear()
            self._update_signals(description, operation_type)

    def undo(self) -> bool:
        """Perform undo operation."""
        if len(self.undo_stack) == 0:
            return False

        self.is_executing = True
        try:
            action = self.undo_stack.pop()
            action.execute_undo()
            self.redo_stack.append(action)
            self._update_signals("Undo: " + self._get_action_description(action), OperationType.BATCH_OPERATION)
            return True
        finally:
            self.is_executing = False

    def redo(self) -> bool:
        """Perform redo operation."""
        if len(self.redo_stack) == 0:
            return False

        self.is_executing = True
        try:
            action = self.redo_stack.pop()
            action.execute_redo()
            self.undo_stack.append(action)
            self._update_signals("Redo: " + self._get_action_description(action), OperationType.BATCH_OPERATION)
            return True
        finally:
            self.is_executing = False

    def can_undo(self) -> bool:
        """Check if undo is available."""
        return len(self.undo_stack) > 0 and not self.is_executing

    def can_redo(self) -> bool:
        """Check if redo is available."""
        return len(self.redo_stack) > 0 and not self.is_executing

    def clear_history(self) -> None:
        """Clear all undo/redo history."""
        self.undo_stack.clear()
        self.redo_stack.clear()
        if self.current_compound is not None:
            self.current_compound = None
        self._update_signals("History cleared", OperationType.BATCH_OPERATION)

    def get_history(self) -> List[Dict[str, Any]]:
        """Get list of undo history items for display."""
        history = []
        for i, action in enumerate(reversed(self.undo_stack)):
            hist_item = {
                "index": i,
                "description": self._get_action_description(action),
                "type": self._get_action_type(action).value,
                "timestamp": self._get_action_timestamp(action).isoformat(),
            }
            history.append(hist_item)
        return history

    def _get_action_description(self, action: UndoAction | CompoundAction) -> str:
        """Get description from action."""
        if isinstance(action, CompoundAction):
            return action.description
        return action.description

    def _get_action_type(self, action: UndoAction | CompoundAction) -> OperationType:
        """Get operation type from action."""
        if isinstance(action, CompoundAction):
            return OperationType.BATCH_OPERATION
        return action.operation_type

    def _get_action_timestamp(self, action: UndoAction | CompoundAction) -> datetime:
        """Get timestamp from action."""
        if isinstance(action, CompoundAction):
            return action.timestamp
        return action.timestamp

    def _update_signals(self, description: str, op_type: OperationType) -> None:
        """Update all relevant signals."""
        self.undo_available.emit(self.can_undo())
        self.redo_available.emit(self.can_redo())
        self.history_changed.emit(self.get_history())
        self.operation_executed.emit(description, op_type)

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about undo/redo history."""
        undo_types = {}
        for action in self.undo_stack:
            op_type = self._get_action_type(action)
            undo_types[op_type.value] = undo_types.get(op_type.value, 0) + 1

        return {
            "undo_stack_size": len(self.undo_stack),
            "redo_stack_size": len(self.redo_stack),
            "operation_types": undo_types,
            "max_stack_size": self.max_stack_size,
        }
