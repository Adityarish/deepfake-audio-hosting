import torch
import torchaudio

from utils.config import settings


_mel_transform: torchaudio.transforms.MelSpectrogram | None = None
_db_transform: torchaudio.transforms.AmplitudeToDB | None = None


def _get_transforms() -> tuple[torchaudio.transforms.MelSpectrogram, torchaudio.transforms.AmplitudeToDB]:
    global _mel_transform, _db_transform
    if _mel_transform is None or _db_transform is None:
        win_length = int(settings.SAMPLE_RATE * (settings.WIN_LENGTH_MS / 1000.0))
        hop_length = int(settings.SAMPLE_RATE * (settings.HOP_LENGTH_MS / 1000.0))
        n_fft = 1024

        _mel_transform = torchaudio.transforms.MelSpectrogram(
            sample_rate=settings.SAMPLE_RATE,
            n_fft=n_fft,
            win_length=win_length,
            hop_length=hop_length,
            n_mels=80,
            center=True,
            power=2.0,
        )
        _db_transform = torchaudio.transforms.AmplitudeToDB(stype="power", top_db=80.0)
    return _mel_transform, _db_transform


def waveform_to_logmel(waveform: torch.Tensor) -> torch.Tensor:
    mel, db = _get_transforms()

    if waveform.dim() != 2 or waveform.size(0) != 1:
        raise ValueError("waveform must be shape (1, T)")

    spec = mel(waveform)
    log_spec = db(spec)

    mean = log_spec.mean()
    std = log_spec.std().clamp_min(1e-6)
    norm = (log_spec - mean) / std

    return norm
