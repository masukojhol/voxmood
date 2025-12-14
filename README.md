# VoxMood

AI-powered voice tone and emotion analysis API.

## Features

- **Emotion Detection** - Analyze audio to detect emotions (happy, sad, angry, neutral, etc.)
- **Vocal Metrics** - Extract pitch, energy, speaking rate, and pause ratios
- **Multiple Formats** - Supports WAV, MP3, WebM, and M4A audio files
- **REST API** - Simple HTTP endpoints with JSON responses
- **Interactive Docs** - Built-in Swagger UI for testing

## Tech Stack

- **Python 3.11+** - Core language
- **FastAPI** - Web framework
- **librosa** - Audio processing
- **SpeechBrain** - Emotion recognition ML model
- **Pydantic** - Data validation

## Quick Start

### Prerequisites

- Python 3.11 or higher
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Installation

```bash
# Clone the repository
git clone https://github.com/masukojhol/voxmood.git
cd voxmood

# Create virtual environment
uv venv
source .venv/bin/activate

# Install dependencies
uv pip install -e ".[dev]"
```

### Run the Server

```bash
# Development mode with hot reload
uvicorn src.voxmood.main:app --reload

# Production mode
uvicorn src.voxmood.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Run Tests

```bash
pytest -v
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/analyze` | Analyze audio file |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc documentation |

## Usage

### Analyze Audio File

```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -F "file=@your-audio.wav"
```

### Response Example

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "duration_seconds": 12.5,
  "overall_emotion": {
    "primary": "happy",
    "confidence": 0.85,
    "all_emotions": {
      "happy": 0.85,
      "sad": 0.03,
      "angry": 0.02,
      "fearful": 0.01,
      "neutral": 0.07,
      "surprised": 0.01,
      "disgusted": 0.01
    }
  },
  "vocal_metrics": {
    "average_pitch_hz": 165.4,
    "pitch_variation": 23.5,
    "energy_level": "medium",
    "speaking_rate_wpm": 142,
    "pause_ratio": 0.15
  },
  "timeline": [],
  "created_at": "2025-01-15T10:30:00Z"
}
```

### Using Python

```python
import httpx

with open("audio.wav", "rb") as f:
    response = httpx.post(
        "http://localhost:8000/api/v1/analyze",
        files={"file": ("audio.wav", f, "audio/wav")}
    )
    result = response.json()
    print(f"Emotion: {result['overall_emotion']['primary']}")
```

## Project Structure

```
voxmood-server/
├── src/voxmood/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings
│   ├── api/routes/          # API endpoints
│   │   ├── health.py        # Health check
│   │   └── analyze.py       # Audio analysis
│   ├── core/                # Core processing
│   │   ├── audio_processor.py
│   │   ├── emotion_model.py
│   │   └── vocal_analyzer.py
│   ├── models/              # Pydantic schemas
│   │   └── schemas.py
│   ├── services/            # Business logic
│   │   └── analysis_service.py
│   └── utils/               # Utilities
│       └── exceptions.py
├── tests/                   # Test suite
├── pyproject.toml           # Dependencies
└── README.md
```

## Configuration

Create a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
```

Available settings:

| Variable | Default | Description |
|----------|---------|-------------|
| HOST | 0.0.0.0 | Server host |
| PORT | 8000 | Server port |
| DEBUG | true | Debug mode |
| MODEL_CACHE_DIR | ./models | ML model cache directory |

## Supported Audio Formats

- WAV (recommended)
- MP3
- WebM
- M4A

**Max file size:** 50MB

## Development

### Code Style

```bash
# Lint
ruff check src/

# Format
ruff format src/

# Type check
mypy src/
```

### Adding Tests

Tests are in the `tests/` directory using pytest:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/voxmood

# Run specific test
pytest tests/test_api/test_health.py -v
```

## License

MIT
