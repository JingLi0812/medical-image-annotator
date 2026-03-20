"""Core annotation data models for Phase 4."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Tuple, Dict, Any, Optional
import numpy as np


@dataclass
class Point:
    """Single annotation point."""
    x: float
    y: float
    z: int = 0
    label: str = ""
    
    def distance_to(self, other: "Point") -> float:
        """Calculate distance to another point."""
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {"x": self.x, "y": self.y, "z": self.z, "label": self.label}
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Point":
        """Deserialize from dict."""
        return Point(x=data["x"], y=data["y"], z=data.get("z", 0), label=data.get("label", ""))


@dataclass
class AnnotationMetadata:
    """Metadata for annotations."""
    source_file: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    user: str = "default"
    description: str = ""
    tags: List[str] = field(default_factory=list)


@dataclass
class SegmentationAnnotation:
    """Segmentation mask annotation."""
    slice_index: int
    mask: np.ndarray
    label: str = "segmentation"
    metadata: Optional[AnnotationMetadata] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = AnnotationMetadata()
    
    def get_bounding_box(self) -> Tuple[int, int, int, int]:
        """Get bounding box (x_min, y_min, x_max, y_max)."""
        coords = np.argwhere(self.mask > 0)
        if len(coords) == 0:
            return (0, 0, 0, 0)
        y_min, x_min = coords.min(axis=0)
        y_max, x_max = coords.max(axis=0)
        return (int(x_min), int(y_min), int(x_max), int(y_max))
    
    def get_area(self) -> int:
        """Get area in pixels."""
        return int(np.sum(self.mask > 0))
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {
            "slice_index": self.slice_index,
            "mask": self.mask.tolist(),
            "label": self.label,
            "metadata": {
                "source_file": self.metadata.source_file,
                "timestamp": self.metadata.timestamp.isoformat(),
                "user": self.metadata.user
            }
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "SegmentationAnnotation":
        """Deserialize from dict."""
        metadata = AnnotationMetadata(
            source_file=data["metadata"]["source_file"],
            timestamp=datetime.fromisoformat(data["metadata"]["timestamp"]),
            user=data["metadata"]["user"]
        )
        return SegmentationAnnotation(
            slice_index=data["slice_index"],
            mask=np.array(data["mask"], dtype=np.uint8),
            label=data["label"],
            metadata=metadata
        )


@dataclass
class ClassificationAnnotation:
    """Classification labels annotation."""
    labels: Dict[str, str] = field(default_factory=dict)
    confidence_scores: Dict[str, float] = field(default_factory=dict)
    metadata: Optional[AnnotationMetadata] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = AnnotationMetadata()
    
    def add_label(self, category: str, value: str, confidence: float = 100.0):
        """Add or update label."""
        self.labels[category] = value
        self.confidence_scores[category] = confidence
    
    def remove_label(self, category: str):
        """Remove label."""
        self.labels.pop(category, None)
        self.confidence_scores.pop(category, None)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {
            "labels": self.labels,
            "confidence_scores": self.confidence_scores,
            "metadata": {
                "source_file": self.metadata.source_file,
                "timestamp": self.metadata.timestamp.isoformat()
            }
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ClassificationAnnotation":
        """Deserialize from dict."""
        ann = ClassificationAnnotation()
        ann.labels = data["labels"]
        ann.confidence_scores = data.get("confidence_scores", {})
        return ann


@dataclass
class LandmarkAnnotation:
    """Landmark points annotation."""
    points: List[Point] = field(default_factory=list)
    landmark_set: str = "custom"
    metadata: Optional[AnnotationMetadata] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = AnnotationMetadata()
    
    def add_point(self, point: Point):
        """Add point."""
        self.points.append(point)
    
    def remove_point(self, index: int):
        """Remove point by index."""
        if 0 <= index < len(self.points):
            self.points.pop(index)
    
    def calculate_pairwise_distances(self) -> np.ndarray:
        """Calculate distances between all point pairs."""
        n = len(self.points)
        distances = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                distances[i, j] = self.points[i].distance_to(self.points[j])
        return distances
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {
            "points": [p.to_dict() for p in self.points],
            "landmark_set": self.landmark_set,
            "metadata": {
                "source_file": self.metadata.source_file,
                "timestamp": self.metadata.timestamp.isoformat()
            }
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "LandmarkAnnotation":
        """Deserialize from dict."""
        points = [Point.from_dict(p) for p in data["points"]]
        return LandmarkAnnotation(
            points=points,
            landmark_set=data["landmark_set"]
        )
