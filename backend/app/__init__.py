"""VIDYA Backend Application Package."""
import os

# Enforce PyTorch backend in HuggingFace Transformers and bypass unrelated global TensorFlow imports
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TORCH", "1")



