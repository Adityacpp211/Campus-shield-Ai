"""
Singleton model loader for ONNX Runtime inference sessions.
Handles graceful fallback when models are not available.
"""
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import onnxruntime as ort
except ImportError:
    ort = None
    logger.warning("ONNX Runtime not available. Using rule-based fallback.")


class ModelLoader:
    """Singleton model loader for ML inference sessions."""

    _instances = {}

    @classmethod
    def get_session(cls, model_path: str) -> Optional[object]:
        """Get or create an ONNX Runtime session for the given model path."""
        if model_path in cls._instances:
            return cls._instances[model_path]

        if not ort:
            logger.warning("ONNX Runtime not installed, model loading skipped.")
            return None

        if not os.path.exists(model_path):
            logger.warning(f"Model file not found: {model_path}")
            return None

        try:
            session = ort.InferenceSession(
                model_path,
                providers=["CPUExecutionProvider"],
            )
            cls._instances[model_path] = session
            logger.info(f"Loaded model: {model_path}")
            return session
        except Exception as e:
            logger.error(f"Failed to load model {model_path}: {e}")
            return None

    @classmethod
    def is_available(cls, model_path: str) -> bool:
        """Check if a model is available and loaded."""
        return model_path in cls._instances and cls._instances[model_path] is not None

    @classmethod
    def clear(cls):
        """Clear all loaded model sessions."""
        cls._instances.clear()
