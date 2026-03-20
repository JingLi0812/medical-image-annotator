"""Undo/Redo system for annotation operations."""

from typing import Callable, Any, List
from src.utils.logger import logger


class UndoRedoManager:
    """Manages undo/redo operations for annotations."""
    
    def __init__(self, max_history: int = 50):
        """Initialize undo/redo manager."""
        self.max_history = max_history
        self.undo_stack: List[dict] = []
        self.redo_stack: List[dict] = []
    
    def record_action(self, action_name: str, data: Any, 
                     undo_callback: Callable, redo_callback: Callable) -> None:
        """Record an action for undo/redo."""
        action = {
            "name": action_name,
            "data": data,
            "undo": undo_callback,
            "redo": redo_callback
        }
        
        self.undo_stack.append(action)
        self.redo_stack.clear()
        
        if len(self.undo_stack) > self.max_history:
            self.undo_stack.pop(0)
        
        logger.debug(f"Action recorded: {action_name}")
    
    def undo(self) -> bool:
        """Perform undo operation."""
        if not self.undo_stack:
            logger.debug("Nothing to undo")
            return False
        
        action = self.undo_stack.pop()
        action["undo"](action["data"])
        self.redo_stack.append(action)
        
        logger.debug(f"Undo: {action['name']}")
        return True
    
    def redo(self) -> bool:
        """Perform redo operation."""
        if not self.redo_stack:
            logger.debug("Nothing to redo")
            return False
        
        action = self.redo_stack.pop()
        action["redo"](action["data"])
        self.undo_stack.append(action)
        
        logger.debug(f"Redo: {action['name']}")
        return True
    
    def can_undo(self) -> bool:
        """Check if undo is available."""
        return len(self.undo_stack) > 0
    
    def can_redo(self) -> bool:
        """Check if redo is available."""
        return len(self.redo_stack) > 0
    
    def clear(self) -> None:
        """Clear all history."""
        self.undo_stack.clear()
        self.redo_stack.clear()
        logger.debug("Undo/Redo history cleared")
