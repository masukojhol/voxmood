"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient

from src.voxmood.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_audio_bytes():
    """Generate simple WAV audio bytes for testing.

    Creates a minimal valid WAV file with a sine wave.
    """
    import io
    import struct
    import math

    # WAV parameters
    sample_rate = 16000
    duration = 1.0  # 1 second
    frequency = 440  # A4 note
    amplitude = 0.5

    # Generate samples
    num_samples = int(sample_rate * duration)
    samples = []
    for i in range(num_samples):
        sample = amplitude * math.sin(2 * math.pi * frequency * i / sample_rate)
        samples.append(int(sample * 32767))  # Convert to 16-bit

    # Create WAV file in memory
    buffer = io.BytesIO()

    # WAV header
    num_channels = 1
    bits_per_sample = 16
    byte_rate = sample_rate * num_channels * bits_per_sample // 8
    block_align = num_channels * bits_per_sample // 8
    data_size = num_samples * block_align

    # Write RIFF header
    buffer.write(b"RIFF")
    buffer.write(struct.pack("<I", 36 + data_size))  # File size - 8
    buffer.write(b"WAVE")

    # Write fmt chunk
    buffer.write(b"fmt ")
    buffer.write(struct.pack("<I", 16))  # Chunk size
    buffer.write(struct.pack("<H", 1))  # Audio format (PCM)
    buffer.write(struct.pack("<H", num_channels))
    buffer.write(struct.pack("<I", sample_rate))
    buffer.write(struct.pack("<I", byte_rate))
    buffer.write(struct.pack("<H", block_align))
    buffer.write(struct.pack("<H", bits_per_sample))

    # Write data chunk
    buffer.write(b"data")
    buffer.write(struct.pack("<I", data_size))
    for sample in samples:
        buffer.write(struct.pack("<h", sample))

    return buffer.getvalue()
