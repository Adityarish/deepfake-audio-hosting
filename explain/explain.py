import torch
import torchaudio


def _pitch_variance(waveform: torch.Tensor, sample_rate: int) -> float:
    pitch = torchaudio.functional.detect_pitch_frequency(waveform, sample_rate)
    pitch = pitch[pitch > 0]
    if pitch.numel() < 2:
        return 0.0
    return float(torch.std(pitch).item())


def _rms_series(waveform: torch.Tensor, frame: int = 1024, hop: int = 512) -> torch.Tensor:
    frames = waveform.unfold(dimension=1, size=frame, step=hop)
    rms = torch.sqrt(torch.mean(frames**2, dim=-1).clamp_min(1e-12))
    return rms


def _energy_variation(waveform: torch.Tensor) -> float:
    if waveform.dim() != 2:
        return 0.0
    frame = 1024
    hop = 512
    if waveform.size(1) < frame:
        return float(torch.var(waveform).item())

    rms = _rms_series(waveform, frame=frame, hop=hop)
    if rms.numel() < 2:
        return 0.0
    return float(torch.var(rms).item())


def _pause_irregularity(waveform: torch.Tensor) -> float:
    """Compute variability of pause durations using RMS energy below a threshold.

    Returns 0 if insufficient frames or no detected pauses. Higher values mean
    more irregular pause lengths.
    """
    if waveform.dim() != 2:
        return 0.0

    rms = _rms_series(waveform)
    if rms.numel() < 4:
        return 0.0

    # Silence threshold: small multiple of median RMS to adapt per file.
    thr = float(torch.median(rms).item()) * 0.3
    if thr <= 0:
        thr = 1e-4

    silent = (rms < thr).flatten()
    if not silent.any():
        return 0.0

    # Measure run lengths of silent frames
    pauses = []
    count = 0
    for v in silent:
        if bool(v.item()):
            count += 1
        elif count > 0:
            pauses.append(count)
            count = 0
    if count > 0:
        pauses.append(count)

    if len(pauses) < 2:
        return 0.0

    pauses_t = torch.tensor(pauses, dtype=torch.float32)
    mean = pauses_t.mean().clamp_min(1e-6)
    cv = float((pauses_t.std() / mean).item())  # coefficient of variation
    return cv


def _spectral_smoothness(logmel: torch.Tensor) -> float:
    if logmel.dim() != 3:
        return 0.0

    s = logmel.squeeze(0)
    if s.size(1) < 3:
        return 0.0

    d = torch.abs(s[:, 1:] - s[:, :-1])
    return float(d.mean().item())


def _hnr_estimate(waveform: torch.Tensor) -> float:
    """Approximate harmonic-to-noise ratio using autocorrelation.

    Returns 0 if insufficient signal. Higher means more harmonic content.
    """
    if waveform.dim() != 2 or waveform.size(1) < 512:
        return 0.0

    x = waveform[0]
    frame = 1024
    hop = 512
    if x.numel() < frame:
        frame = x.numel()
        hop = frame // 2 if frame >= 2 else 1

    # Use one representative frame (middle) for speed.
    start = max(0, (x.numel() - frame) // 2)
    seg = x[start : start + frame]
    seg = seg - seg.mean()
    if seg.abs().max() == 0:
        return 0.0

    autocorr = torch.fft.ifft(torch.fft.fft(seg) * torch.conj(torch.fft.fft(seg))).real
    autocorr = autocorr[: frame // 2]
    r0 = autocorr[0].clamp_min(1e-8)
    r1 = autocorr[1:].max().clamp_min(1e-8)
    hnr = 10.0 * torch.log10(r1 / (r0 - r1 + 1e-8))
    return float(hnr.item())


def _level(value: float, low: float, high: float) -> str:
    if value < low:
        return "low"
    if value > high:
        return "high"
    return "medium"


def compute_evidence(*, waveform: torch.Tensor, logmel: torch.Tensor, sample_rate: int) -> dict:
    """Compute objective acoustic evidence metrics and normalized levels."""
    pitch_var = _pitch_variance(waveform, sample_rate)
    loud_var = _energy_variation(waveform)
    pause_irreg = _pause_irregularity(waveform)
    smooth = _spectral_smoothness(logmel)
    hnr = _hnr_estimate(waveform)

    evidence = {
        "pitch_variance": {
            "value": pitch_var,
            "level": _level(pitch_var, low=10.0, high=50.0),
        },
        "loudness_variance": {
            "value": loud_var,
            "level": _level(loud_var, low=1e-4, high=1e-3),
        },
        "pause_irregularity": {
            "value": pause_irreg,
            "level": _level(pause_irreg, low=0.2, high=0.8),
        },
        "spectral_smoothness": {
            "value": smooth,
            "level": _level(smooth, low=0.4, high=1.0),
        },
        "hnr": {
            "value": hnr,
            "level": _level(hnr, low=5.0, high=20.0),
        },
    }

    return evidence


def generate_explanation(*, evidence: dict, classification: str, confidence: float) -> str:
    """Compose a 2-3 sentence plain-English explanation from evidence levels.

    Only includes descriptors that support the predicted classification.
    Never mentions characteristics that support the opposite class.
    Explains the connection between detected characteristics and the classification.
    """

    def _lvl(key: str) -> str:
        return evidence.get(key, {}).get("level", "medium")

    # Map each descriptor and its support tag.
    # Heuristics: low pitch/loudness/pause/smoothness/HNR → AI; opposite → Human.
    pitch_level = _lvl("pitch_variance")
    pitch_descriptors = {
        ("low", "SUPPORTS_AI"): "very consistent pitch",
        ("medium", "NEUTRAL"): "moderate pitch variation",
        ("high", "SUPPORTS_HUMAN"): "natural pitch variation",
    }
    pitch_desc, pitch_support = next(
        (desc, support) for (level, support), desc in pitch_descriptors.items() if level == pitch_level
    )

    loud_level = _lvl("loudness_variance")
    loud_descriptors = {
        ("low", "SUPPORTS_AI"): "minimal loudness changes",
        ("medium", "NEUTRAL"): "some loudness changes",
        ("high", "SUPPORTS_HUMAN"): "dynamic loudness shifts",
    }
    loud_desc, loud_support = next(
        (desc, support) for (level, support), desc in loud_descriptors.items() if level == loud_level
    )

    pause_level = _lvl("pause_irregularity")
    pause_descriptors = {
        ("low", "SUPPORTS_AI"): "uniform timing between phrases",
        ("medium", "NEUTRAL"): "some variation in timing",
        ("high", "SUPPORTS_HUMAN"): "irregular pauses",
    }
    pause_desc, pause_support = next(
        (desc, support) for (level, support), desc in pause_descriptors.items() if level == pause_level
    )

    # Note: higher smoothness metric means more irregular spectral changes.
    smooth_level = _lvl("spectral_smoothness")
    smooth_descriptors = {
        ("low", "SUPPORTS_AI"): "smooth, uniform vocal texture",
        ("medium", "NEUTRAL"): "moderately detailed vocal texture",
        ("high", "SUPPORTS_HUMAN"): "rich and irregular spectral detail",
    }
    smooth_desc, smooth_support = next(
        (desc, support) for (level, support), desc in smooth_descriptors.items() if level == smooth_level
    )

    hnr_level = _lvl("hnr")
    hnr_descriptors = {
        ("low", "SUPPORTS_AI"): "a more noise-like tone",
        ("medium", "NEUTRAL"): "a balanced mix of harmonic and noise components",
        ("high", "SUPPORTS_HUMAN"): "a clear harmonic tone",
    }
    hnr_desc, hnr_support = next(
        (desc, support) for (level, support), desc in hnr_descriptors.items() if level == hnr_level
    )

    # Collect all descriptors with their support tags and categories
    descriptors_with_tags = [
        ("pitch", pitch_desc, pitch_support),
        ("loudness", loud_desc, loud_support),
        ("timing", pause_desc, pause_support),
        ("texture", smooth_desc, smooth_support),
        ("tone", hnr_desc, hnr_support),
    ]

    # Filter by classification: only include matching support tags
    target_support = "SUPPORTS_AI" if classification == "AI_GENERATED" else "SUPPORTS_HUMAN"
    
    filtered_descriptors = [
        desc for _, desc, support in descriptors_with_tags if support == target_support
    ]
    
    if not filtered_descriptors:
        # Fallback if no supporting descriptors: use neutral ones
        filtered_descriptors = [
            desc for _, desc, support in descriptors_with_tags if support == "NEUTRAL"
        ]

    # Build multi-sentence explanation
    if classification == "AI_GENERATED":
        characteristics = ", ".join(filtered_descriptors)
        sentence1 = f"The audio exhibits {characteristics}."
        sentence2 = "These characteristics are commonly associated with synthesized speech and suggest an artificially produced voice."
        return f"{sentence1} {sentence2}"
    else:
        # HUMAN
        characteristics = ", ".join(filtered_descriptors)
        sentence1 = f"The recording shows {characteristics}."
        sentence2 = "These variations in pitch, timing, and vocal texture are commonly found in naturally produced speech and suggest a human voice."
        return f"{sentence1} {sentence2}"
