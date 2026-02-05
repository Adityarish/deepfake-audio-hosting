import os


def get_env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


class Settings:
    API_KEY_ENV = "VOICEDETECTOR_API_KEY"
    MODEL_PATH_ENV = "VOICEDETECTOR_MODEL_PATH"

    SUPPORTED_LANGUAGES = {"tamil", "english", "hindi", "malayalam", "telugu"}

    SAMPLE_RATE = 16000
    N_MELS = 128
    WIN_LENGTH_MS = 25
    HOP_LENGTH_MS = 10
    
    # Temperature scaling for confidence calibration (reduces overconfidence)
    # Higher values = more conservative confidence scores
    # Configurable via VOICEDETECTOR_TEMPERATURE environment variable
    TEMPERATURE = float(get_env("VOICEDETECTOR_TEMPERATURE", "2.5"))


settings = Settings()
