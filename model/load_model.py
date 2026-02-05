import os
from typing import Any

import torch

from model.model import build_resnet18_binary
from utils.config import get_env, settings


_model: torch.nn.Module | None = None
_device: torch.device | None = None


def get_device() -> torch.device:
    global _device
    if _device is None:
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return _device


def load_model() -> torch.nn.Module:
    global _model
    if _model is not None:
        return _model

    device = get_device()

    model = build_resnet18_binary(pretrained=True)
    model.to(device)

    model_path = get_env(settings.MODEL_PATH_ENV)
    if model_path is not None and os.path.exists(model_path):
        state: Any = torch.load(model_path, map_location=device)
        if isinstance(state, dict) and "state_dict" in state and isinstance(state["state_dict"], dict):
            state = state["state_dict"]
        if isinstance(state, dict):
            model.load_state_dict(state, strict=False)

    model.eval()
    _model = model
    return _model
