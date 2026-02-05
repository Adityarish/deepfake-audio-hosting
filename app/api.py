from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import torch

from app.auth import require_api_key
from audio.features import waveform_to_logmel
from audio.preprocess import AudioDecodeError, decode_base64_mp3_to_waveform
from explain.explain import compute_evidence, generate_explanation
from model.load_model import get_device, load_model
from utils.config import settings


router = APIRouter()


class VoiceDetectionRequest(BaseModel):
    audioBase64: str = Field(..., min_length=1)
    language: str = Field(..., min_length=1)


class VoiceDetectionResponse(BaseModel):
    status: str
    language: str
    classification: str
    confidenceScore: float
    explanation: str


class ErrorResponse(BaseModel):
    status: str
    error: str


@router.post("/api/voice-detection", response_model=VoiceDetectionResponse, dependencies=[Depends(require_api_key)])
def voice_detection(req: VoiceDetectionRequest) -> VoiceDetectionResponse:
    language = req.language.strip().lower()
    if language not in settings.SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail={"status": "error", "error": "Unsupported language"},
        )

    try:
        waveform = decode_base64_mp3_to_waveform(req.audioBase64)
    except AudioDecodeError as e:
        raise HTTPException(
            status_code=400,
            detail={"status": "error", "error": str(e)},
        )

    logmel = waveform_to_logmel(waveform)

    x = logmel.unsqueeze(0)

    device = get_device()
    model = load_model()

    with torch.inference_mode():
        logits = model(x.to(device))
        # Apply temperature scaling to calibrate confidence scores
        scaled_logits = logits / settings.TEMPERATURE
        probs = torch.softmax(scaled_logits, dim=-1)[0]

    ai_prob = float(probs[1].item())
    human_prob = float(probs[0].item())

    if ai_prob >= human_prob:
        label = "AI_GENERATED"
        conf = ai_prob
    else:
        label = "HUMAN"
        conf = human_prob

    evidence = compute_evidence(waveform=waveform, logmel=logmel, sample_rate=settings.SAMPLE_RATE)

    explanation = generate_explanation(
        evidence=evidence,
        classification=label,
        confidence=conf,
    )

    return VoiceDetectionResponse(
        status="success",
        language=language,
        classification=label,
        confidenceScore=conf,
        explanation=explanation,
    )
