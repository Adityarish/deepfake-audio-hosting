import base64
import io

import numpy as np
import torch
from pydub import AudioSegment

from utils.config import settings


class AudioDecodeError(Exception):
    pass


def decode_base64_mp3_to_waveform(audio_b64: str) -> torch.Tensor:
    try:
        mp3_bytes = base64.b64decode(audio_b64, validate=True)
    except Exception as e:
        raise AudioDecodeError("Invalid Base64 audio") from e

    try:
        seg = AudioSegment.from_file(io.BytesIO(mp3_bytes), format="mp3")
    except Exception as e:
        raise AudioDecodeError("Invalid MP3 audio") from e

    seg = seg.set_channels(1)
    seg = seg.set_frame_rate(settings.SAMPLE_RATE)

    samples = np.array(seg.get_array_of_samples())

    if seg.sample_width == 1:
        denom = float(2**7)
    elif seg.sample_width == 2:
        denom = float(2**15)
    elif seg.sample_width == 4:
        denom = float(2**31)
    else:
        denom = float(np.iinfo(samples.dtype).max)

    waveform = (samples.astype(np.float32) / denom).clip(-1.0, 1.0)
    return torch.from_numpy(waveform).unsqueeze(0)
