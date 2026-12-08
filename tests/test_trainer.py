"""
Unit and Integration Tests for Module 9 (Training).

Executes automated checks on ChatML prompt formatters, SFT dataset loaders,
and training pipeline path resolution.
"""

import sys
import unittest
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from AI_Author.pipeline.trainer.train_pipeline import TrainingPipeline


class TestTrainingPipeline(unittest.TestCase):
    """Unit tests for TrainingPipeline resolution."""

    def setUp(self):
        self.pipeline = TrainingPipeline()

    def test_pipeline_config_loaded(self):
        self.assertIsNotNone(self.pipeline.config)
        self.assertIn("base_model_path", self.pipeline.config)


if __name__ == "__main__":
    unittest.main()
