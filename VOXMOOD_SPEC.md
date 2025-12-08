# VoxMood - Voice Tone Analysis Project

## Project Overview

Build an open-source voice tone and emotion analysis API called **VoxMood**. This is a Python-based server that analyzes audio input and returns emotional sentiment, mood indicators, and vocal characteristics.

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.11+ |
| Framework | FastAPI |
| Audio Processing | librosa, pydub, webrtcvad |
| ML Models | speechbrain, transformers (Wav2Vec2) |
| Database | PostgreSQL (optional) |
| Queue | Redis + Celery |
| Containerization | Docker & Docker Compose |

## Core Features

1. **Audio Upload API** - Accept audio files (WAV, MP3, WebM, M4A) via REST endpoint
2. **Real-time Analysis** - WebSocket endpoint for streaming audio analysis
3. **Emotion Detection** - Detect emotions: happy, sad, angry, fearful, neutral, surprised, disgusted
4. **Vocal Metrics** - Extract pitch, energy, speaking rate, pauses, voice tremor
5. **Confidence Scores** - Return probability scores for each detected emotion
6. **Timeline Analysis** - Segment-wise emotion breakdown for longer audio
7. **Batch Processing** - Queue system for processing multiple files

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/analyze` | Upload and analyze single audio file |
| POST | `/api/v1/analyze/batch` | Upload multiple files for batch processing |
| GET | `/api/v1/analysis/{id}` | Get analysis result by ID |
| WS | `/api/v1/stream` | WebSocket for real-time streaming analysis |
| GET | `/api/v1/health` | Health check endpoint |

## Response Format

```json
{
  "id": "uuid",
  "status": "completed",
  "duration_seconds": 12.5,
  "overall_emotion": {
    "primary": "happy",
    "confidence": 0.85,
    "all_emotions": {
      "happy": 0.85,
      "neutral": 0.10,
      "sad": 0.03,
      "angry": 0.02
    }
  },
  "vocal_metrics": {
    "average_pitch_hz": 165.4,
    "pitch_variation": 23.5,
    "energy_level": "medium",
    "speaking_rate_wpm": 142,
    "pause_ratio": 0.15
  },
  "timeline": [
    {
      "start": 0.0,
      "end": 3.2,
      "emotion": "neutral",
      "confidence": 0.78
    }
  ],
  "created_at": "2025-01-15T10:30:00Z"
}
```

## Project Structure

```
voxmood/
├── README.md
├── LICENSE (MIT)
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
├── src/
│   └── voxmood/
│       ├── __init__.py
│       ├── main.py                 # FastAPI app entry
│       ├── config.py               # Settings & env vars
│       ├── api/
│       │   ├── __init__.py
│       │   ├── routes/
│       │   │   ├── analyze.py
│       │   │   ├── health.py
│       │   │   └── websocket.py
│       │   └── dependencies.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── audio_processor.py  # Audio preprocessing
│       │   ├── feature_extractor.py # librosa features
│       │   ├── emotion_model.py    # ML model wrapper
│       │   └── vocal_analyzer.py   # Pitch, energy, rate
│       ├── models/
│       │   ├── __init__.py
│       │   ├── schemas.py          # Pydantic models
│       │   └── database.py         # SQLAlchemy models (optional)
│       ├── services/
│       │   ├── __init__.py
│       │   ├── analysis_service.py
│       │   └── queue_service.py    # Celery tasks
│       └── utils/
│           ├── __init__.py
│           ├── audio_utils.py
│           └── exceptions.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_api/
│   └── test_core/
├── scripts/
│   ├── download_models.py
│   └── benchmark.py
└── docs/
    ├── API.md
    └── DEPLOYMENT.md
```

---

## Commands

### Initial Setup

```bash
# Navigate to project
cd ~/Documents/Projects/tutorial/personal

# Create virtual environment (using uv - fast Python package manager)
uv venv
source .venv/bin/activate

# Or using standard venv
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies (after creating pyproject.toml)
uv pip install -e ".[dev]"

# Or using pip
pip install -e ".[dev]"
```

### Create Project Structure

```bash
# Create directory structure
mkdir -p src/voxmood/{api/routes,core,models,services,utils}
mkdir -p tests/{test_api,test_core}
mkdir -p scripts docs

# Create __init__.py files
touch src/voxmood/__init__.py
touch src/voxmood/api/__init__.py
touch src/voxmood/api/routes/__init__.py
touch src/voxmood/core/__init__.py
touch src/voxmood/models/__init__.py
touch src/voxmood/services/__init__.py
touch src/voxmood/utils/__init__.py
touch tests/__init__.py
touch tests/test_api/__init__.py
touch tests/test_core/__init__.py

# Create main files
touch src/voxmood/main.py
touch src/voxmood/config.py
touch src/voxmood/api/routes/analyze.py
touch src/voxmood/api/routes/health.py
touch src/voxmood/api/routes/websocket.py
touch src/voxmood/api/dependencies.py
touch src/voxmood/core/audio_processor.py
touch src/voxmood/core/feature_extractor.py
touch src/voxmood/core/emotion_model.py
touch src/voxmood/core/vocal_analyzer.py
touch src/voxmood/models/schemas.py
touch src/voxmood/models/database.py
touch src/voxmood/services/analysis_service.py
touch src/voxmood/services/queue_service.py
touch src/voxmood/utils/audio_utils.py
touch src/voxmood/utils/exceptions.py

# Create config files
touch pyproject.toml
touch Dockerfile
touch docker-compose.yml
touch .env.example
touch .gitignore
touch LICENSE
touch CONTRIBUTING.md
touch CHANGELOG.md

# Create test files
touch tests/conftest.py

# Create scripts
touch scripts/download_models.py
touch scripts/benchmark.py

# Create docs
touch docs/API.md
touch docs/DEPLOYMENT.md
```

### Run Development Server

```bash
# Run locally with hot reload
uvicorn src.voxmood.main:app --reload --host 0.0.0.0 --port 8000

# Run with specific workers
uvicorn src.voxmood.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Docker Commands

```bash
# Build image
docker build -t voxmood:latest .

# Run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop containers
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

### Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=src/voxmood --cov-report=html

# Run specific test file
pytest tests/test_api/test_analyze.py -v

# Run tests matching pattern
pytest -k "test_emotion" -v
```

### Linting & Type Checking

```bash
# Lint with ruff
ruff check src/
ruff check src/ --fix  # Auto-fix issues

# Format with ruff
ruff format src/

# Type check with mypy
mypy src/

# Run all checks
ruff check src/ && ruff format --check src/ && mypy src/
```

### Git Commands

```bash
# Create feature branch
git checkout -b feature/audio-upload

# Stage and commit
git add .
git commit -m "feat: add audio upload endpoint"

# Push feature branch
git push -u origin feature/audio-upload

# Create PR (using GitHub CLI)
gh pr create --title "Add audio upload endpoint" --body "Description here"

# Merge to main (after PR approval)
git checkout main
git pull origin main
git merge feature/audio-upload
git push origin main
```

### Model Management

```bash
# Download pre-trained models
python scripts/download_models.py

# Run benchmark
python scripts/benchmark.py --input samples/test.wav
```

---

## Implementation Phases

### Phase 1 - MVP (Week 1-2)
- [ ] Basic FastAPI setup with health endpoint
- [ ] Audio upload and preprocessing
- [ ] Simple emotion detection using speechbrain
- [ ] JSON response with basic emotions
- [ ] Basic tests

### Phase 2 - Enhanced (Week 3-4)
- [ ] Vocal metrics extraction (pitch, energy, rate)
- [ ] Timeline segmentation
- [ ] WebSocket streaming support
- [ ] Enhanced error handling

### Phase 3 - Production (Week 5-6)
- [ ] Redis queue for batch processing
- [ ] PostgreSQL for history (optional)
- [ ] Docker optimization
- [ ] Comprehensive tests
- [ ] API rate limiting

### Phase 4 - Polish (Week 7-8)
- [ ] Documentation
- [ ] GitHub Actions CI/CD
- [ ] Performance benchmarks
- [ ] Demo frontend (optional)
- [ ] Release v1.0.0

---

## GitHub Repository Setup

### Repository Settings
- **Name:** `voxmood`
- **Description:** "AI-powered voice tone and emotion analysis API"
- **Topics:** `voice-analysis`, `emotion-detection`, `speech-processing`, `fastapi`, `machine-learning`, `audio-processing`, `sentiment-analysis`
- **License:** MIT

### Branch Strategy
| Branch | Purpose |
|--------|---------|
| `main` | Stable releases |
| `develop` | Development integration |
| `feature/*` | New features |
| `fix/*` | Bug fixes |
| `release/*` | Release preparation |

### Branch Protection Rules (main)
- Require pull request before merging
- Require approvals (1+)
- Require status checks to pass
- Do not allow bypassing settings

---

## Quick Reference

```bash
# One-liner to create full structure
cd ~/Documents/Projects/tutorial/personal && \
mkdir -p src/voxmood/{api/routes,core,models,services,utils} tests/{test_api,test_core} scripts docs && \
find src tests -type d -exec touch {}/__init__.py \;
```

```bash
# Start fresh development session
cd ~/Documents/Projects/tutorial/personal && \
source .venv/bin/activate && \
uvicorn src.voxmood.main:app --reload
```

---

## Notes

- Keep dependencies minimal for easy installation
- Make ML models downloadable separately (don't commit large files)
- Support CPU-only inference by default
- Add clear error messages for audio format issues
- Include sample audio files in `tests/fixtures/`
- Write docstrings for all public functions
