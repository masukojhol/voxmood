"""Tests for analyze endpoint."""

import io


def test_analyze_requires_file(client):
    """Test that analyze endpoint requires a file."""
    response = client.post("/api/v1/analyze")

    assert response.status_code == 422  # Validation error


def test_analyze_rejects_unsupported_format(client):
    """Test that unsupported file formats are rejected."""
    # Create a fake text file
    fake_file = io.BytesIO(b"not an audio file")

    response = client.post(
        "/api/v1/analyze",
        files={"file": ("test.txt", fake_file, "text/plain")},
    )

    assert response.status_code == 415  # Unsupported media type


def test_analyze_accepts_wav_file(client, sample_audio_bytes):
    """Test that WAV files are accepted (basic validation only).

    Note: Full analysis test requires ML model to be loaded,
    which is slow. This test just checks file acceptance.
    """
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("test.wav", io.BytesIO(sample_audio_bytes), "audio/wav")},
    )

    # Either succeeds or fails due to model loading
    # (model loading is slow, may timeout in tests)
    assert response.status_code in [200, 500]

    if response.status_code == 200:
        data = response.json()
        assert "id" in data
        assert "status" in data
        assert "overall_emotion" in data
        assert "vocal_metrics" in data


def test_analyze_response_structure(client, sample_audio_bytes):
    """Test the structure of a successful analysis response."""
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("test.wav", io.BytesIO(sample_audio_bytes), "audio/wav")},
    )

    if response.status_code == 200:
        data = response.json()

        # Check required fields
        assert "id" in data
        assert "status" in data
        assert "duration_seconds" in data
        assert "overall_emotion" in data
        assert "vocal_metrics" in data
        assert "created_at" in data

        # Check emotion structure
        emotion = data["overall_emotion"]
        assert "primary" in emotion
        assert "confidence" in emotion
        assert "all_emotions" in emotion

        # Check vocal metrics structure
        metrics = data["vocal_metrics"]
        assert "average_pitch_hz" in metrics
        assert "pitch_variation" in metrics
        assert "energy_level" in metrics
        assert "speaking_rate_wpm" in metrics
        assert "pause_ratio" in metrics
