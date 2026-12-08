"""Regression tests for decoder-adapter acceptance.

FFmpeg exits 0 after skipping corrupt frames and still hashes the decodable
prefix, so a clean exit does not mean a clean decode.
"""
import pytest

from backend.decoders import adapters

SHA = 'SHA256=' + 'a' * 64

DAMAGE = {
    'header-missing': 'Header missing',
    'decode-error': 'Error while decoding stream #0:0: Invalid data found when processing input',
    # FFmpeg 7 reports a dropped packet this way; older builds used the line above.
    'packet-submit-error': ('[aist#0:0/mp3 @ 0x55d0] [dec:mp3float @ 0x55e0] '
                            'Error submitting packet to decoder: Invalid data found when processing input'),
    # Demuxer-level damage is only a warning, and the file still hashes.
    'corrupt-packet': '[wav @ 0x55d0] Packet corrupt (stream = 0, dts = 16000).',
    'truncated-packet': 'Truncating packet of size 1024 to 37',
}


@pytest.mark.parametrize('stderr', DAMAGE.values(), ids=DAMAGE.keys())
def test_ffmpeg_damage_in_stderr_is_not_accepted(stderr):
    assert adapters.accepted('ffmpeg', 0, SHA, stderr) is False


def test_ffmpeg_clean_decode_is_accepted():
    assert adapters.accepted('ffmpeg', 0, SHA, '') is True


def test_ffmpeg_benign_warning_does_not_change_acceptance():
    # `-v warning` is required to see demuxer corruption, so unrelated warnings
    # must not fail an otherwise clean decode.
    assert adapters.accepted('ffmpeg', 0, SHA, 'Estimating duration from bitrate, this may be inaccurate\n') is True


def test_ffmpeg_argv_requests_warning_level_logs(monkeypatch):
    # `-v error` hides "Packet corrupt", the demuxer warning acceptance relies on.
    monkeypatch.setattr(adapters, 'executable_for', lambda name: '/usr/bin/ffmpeg')
    argv = adapters.command('ffmpeg', '/input/audio')
    assert argv[argv.index('-v') + 1] == 'warning'
