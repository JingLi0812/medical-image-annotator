"""Comprehensive unit tests for Phase 4 annotation system."""

import unittest
import tempfile
import os
from pathlib import Path
from datetime import datetime
import numpy as np
import sqlite3

from src.models.annotation import (
    Point, SegmentationAnnotation, ClassificationAnnotation, LandmarkAnnotation
)
from src.ui_layer.drawing_tools import (
    FreehandTool, RectangleTool, CircleTool, PolygonTool, MagicWandTool
)
from src.data_layer.annotation_store import AnnotationStore


class TestPointAnnotation(unittest.TestCase):
    """Test Point model."""

    def test_point_creation(self):
        """Test creating a point."""
        point = Point(x=100, y=200, z=0)
        self.assertEqual(point.x, 100)
        self.assertEqual(point.y, 200)
        self.assertEqual(point.z, 0)

    def test_point_distance(self):
        """Test distance calculation between points."""
        p1 = Point(x=0, y=0, z=0)
        p2 = Point(x=3, y=4, z=0)
        distance = p1.distance_to(p2)
        self.assertAlmostEqual(distance, 5.0, places=5)

    def test_point_serialization(self):
        """Test point to_dict/from_dict."""
        point = Point(x=50, y=100, z=5)
        point_dict = point.to_dict()
        restored = Point.from_dict(point_dict)
        self.assertEqual(point.x, restored.x)
        self.assertEqual(point.y, restored.y)
        self.assertEqual(point.z, restored.z)


class TestSegmentationAnnotation(unittest.TestCase):
    """Test SegmentationAnnotation model."""

    def setUp(self):
        """Create test mask."""
        self.test_mask = np.zeros((256, 256), dtype=np.uint8)
        self.test_mask[50:150, 50:150] = 1

    def test_segmentation_creation(self):
        """Test creating segmentation annotation."""
        seg = SegmentationAnnotation(
            slice_index=5,
            mask=self.test_mask,
            label="tumor"
        )
        self.assertEqual(seg.slice_index, 5)
        self.assertEqual(seg.label, "tumor")
        np.testing.assert_array_equal(seg.mask, self.test_mask)

    def test_segmentation_bounding_box(self):
        """Test bounding box calculation."""
        seg = SegmentationAnnotation(
            slice_index=0,
            mask=self.test_mask,
            label="region"
        )
        bbox = seg.get_bounding_box()
        self.assertEqual(bbox, (50, 50, 150, 150))

    def test_segmentation_area(self):
        """Test area calculation."""
        seg = SegmentationAnnotation(
            slice_index=0,
            mask=self.test_mask,
            label="region"
        )
        area = seg.get_area()
        self.assertEqual(area, 10000)


class TestClassificationAnnotation(unittest.TestCase):
    """Test ClassificationAnnotation model."""

    def test_classification_creation(self):
        """Test creating classification annotation."""
        labels = {"anatomy": "Chest", "pathology": "Pneumonia"}
        class_ann = ClassificationAnnotation(labels=labels)
        self.assertEqual(class_ann.labels, labels)

    def test_classification_add_label(self):
        """Test adding labels."""
        class_ann = ClassificationAnnotation()
        class_ann.add_label("pathology", "Normal")
        self.assertIn("pathology", class_ann.labels)


class TestLandmarkAnnotation(unittest.TestCase):
    """Test LandmarkAnnotation model."""

    def test_landmark_creation(self):
        """Test creating landmark annotation."""
        points = [Point(10, 20, 0), Point(30, 40, 0)]
        landmark = LandmarkAnnotation(
            points=points,
            landmark_set="custom"
        )
        self.assertEqual(len(landmark.points), 2)


class TestDrawingTools(unittest.TestCase):
    """Test drawing tools."""

    def setUp(self):
        """Setup test canvas."""
        self.canvas = np.zeros((256, 256), dtype=np.uint8)

    def test_freehand_tool_creation(self):
        """Test freehand tool initialization."""
        tool = FreehandTool(brush_size=5)
        self.assertEqual(tool.brush_size, 5)

    def test_rectangle_tool(self):
        """Test rectangle tool."""
        tool = RectangleTool()
        mask = tool.generate_mask(
            self.canvas.shape,
            points=[(50, 50), (150, 150)]
        )
        self.assertGreater(np.sum(mask), 0)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], exit=False, verbosity=2)


if __name__ == "__main__":
    run_tests()
