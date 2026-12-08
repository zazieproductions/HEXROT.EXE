"""FFmpeg acceptance against real decoder output.

FFmpeg exits 0 after skipping corrupt frames and still hashes the decodable
prefix, so the adapter's damage patterns have to match what the real binary
logs, not only hand-written strings.
"""
import subprocess
from pathlib import Path

import pytest

from backend.decoders.adapters import accepted, command, executable_for, interpret

FIX = Path(__file__).parents[1] / 'fixtures' / 'reference.wav'
FFMPEG = executable_for('ffmpeg')
pytestmark = pytest.mark.skipif(FFMPEG is None, reason='ffmpeg not installed')


def decode(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(command('ffmpeg', str(path)), capture_output=True, text=True, timeout=20)


def corrupt_mp3(tmp_path: Path) -> Path:
    """Encode a short MP3, then splice zero bytes into the middle of it.

    The frames before and after the splice stay valid, so FFmpeg decodes a prefix,
    skips the damage and exits 0 — the case an exit status cannot distinguish from
    a clean decode.
    """
    clean = tmp_path / 'clean.mp3'
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', str(FIX), '-ar', '44100', '-b:a', '128k', str(clean)],
                   check=True, capture_output=True, text=True, timeout=20)
    data = clean.read_bytes()
    assert len(data) > 1600
    offset = len(data) // 4
    path = tmp_path / 'corrupt.mp3'
    path.write_bytes(data[:offset] + b'\x00' * 768 + data[offset:])
    return path


def test_real_corrupt_mp3_is_not_accepted(tmp_path):
    proc = decode(corrupt_mp3(tmp_path))
    fields = interpret('ffmpeg', proc.stdout)
    assert proc.returncode == 0
    assert fields['output_sha256']
    assert proc.stderr
    assert accepted('ffmpeg', proc.returncode, proc.stdout, proc.stderr) is False


def test_real_clean_wav_is_accepted():
    """Guard against a damage pattern that rejects everything, clean input included."""
    proc = decode(FIX)
    assert proc.returncode == 0
    assert accepted('ffmpeg', proc.returncode, proc.stdout, proc.stderr) is True
