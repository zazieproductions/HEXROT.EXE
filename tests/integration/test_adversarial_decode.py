"""Decoder-level checks for the adversarial mutation experiments.

The module is skipped unless an OS sandbox is available. Each test also skips
when FFmpeg is absent. The Linux CI job installs bubblewrap and FFmpeg, so these
assertions run there instead of only on a developer machine.

These are process observations, not exploitability claims.
"""
from __future__ import annotations
import subprocess
from pathlib import Path

import pytest

from backend.decoders.adapters import executable_for
from backend.mutation.engine import generate
from backend.parsers.audio import analyze
from backend.workers.isolation import isolation_status
from backend.workers.runner import execute

WAV_FIX = Path(__file__).parents[1] / 'fixtures' / 'reference.wav'
AIFF_FIX = Path(__file__).parents[1] / 'fixtures' / 'reference.aiff'
WAV_REJECTIONS = ('fmt_codec_confusion', 'fmt_short_declared', 'channel_count_zero')
WAV_EXPERIMENTS = (*WAV_REJECTIONS, 'fmt_block_align_zero')
FLAC_EXPERIMENTS = ('flac_last_block_clear', 'flac_streaminfo_extreme')
MP3_EXPERIMENTS = ('id3_frame_overflow', 'id3_unsync_flag', 'mp3_frame_header_scrub')

pytestmark = pytest.mark.skipif(not isolation_status()['available'], reason='OS sandbox unavailable')


def write_aifc(source: Path, target: Path) -> None:
    """Promote the AIFF fixture to AIFC with a decodable 22-byte COMM field."""
    data = source.read_bytes()
    body = b''
    for chunk in analyze(source, source.name)['chunks']:
        if chunk['kind'] != 'chunk':
            continue
        payload = data[chunk['offset'] + 8:chunk['offset'] + 8 + chunk['actual_size']]
        if chunk['name'] == 'COMM':
            payload += b'NONE'
        body += data[chunk['offset']:chunk['offset'] + 4] + len(payload).to_bytes(4, 'big') + payload + (b'\0' if len(payload) & 1 else b'')
    target.write_bytes(b'FORM' + (len(body) + 4).to_bytes(4, 'big') + b'AIFC' + body)


@pytest.fixture(scope='module')
def media(tmp_path_factory):
    ffmpeg = executable_for('ffmpeg')
    if not ffmpeg:
        pytest.skip('ffmpeg not installed')
    root = tmp_path_factory.mktemp('adversarial-media')
    flac, mp3 = root / 'reference.flac', root / 'reference.mp3'
    try:
        for target, codec in ((flac, 'flac'), (mp3, 'libmp3lame')):
            subprocess.run([ffmpeg, '-v', 'error', '-y', '-i', str(WAV_FIX), '-c:a', codec, str(target)],
                           check=True, capture_output=True, timeout=20)
    except subprocess.CalledProcessError as exc:
        pytest.skip(f'ffmpeg could not encode test media: {exc.stderr[:200]!r}')
    from mutagen.id3 import ID3, TIT2
    tags = ID3(mp3)
    tags.add(TIT2(encoding=3, text=['hexrot adversarial']))
    tags.save(mp3)
    aifc = root / 'reference.aifc'
    write_aifc(AIFF_FIX, aifc)
    return {'WAV': WAV_FIX, 'AIFC': aifc, 'FLAC': flac, 'MP3': mp3}


def variant(media, fmt: str, strategy: str, tmp_path: Path) -> Path:
    source = media[fmt]
    mutated, _ = generate(source.read_bytes(), analyze(source, source.name), strategy, 42, 0)
    target = tmp_path / f'{fmt.lower()}-{strategy}{source.suffix}'
    target.write_bytes(mutated)
    return target


def decode(path: Path) -> dict:
    result = execute(path.resolve(), 'ffmpeg', 5, 1024)
    assert result['infrastructure_error'] is None, result['infrastructure_error']
    assert not result['timed_out'] and not result['resource_exceeded'], result
    assert result['accepted'] is not None, result
    return result


def replay(path: Path, label: str) -> dict:
    first, second = decode(path), decode(path)
    assert (first['accepted'], first['exit_code'], first['signal'], first['output_sha256']) == \
           (second['accepted'], second['exit_code'], second['signal'], second['output_sha256']), label
    return first


def test_wav_decoder_facing_mutations_are_deterministic(media, tmp_path):
    for strategy in WAV_EXPERIMENTS:
        first = replay(variant(media, 'WAV', strategy, tmp_path), strategy)
        if strategy in WAV_REJECTIONS:
            assert first['accepted'] is False, (strategy, first['exit_code'], first['stderr'])
            assert first['abnormal'] is False, strategy


def test_flac_metadata_boundary_changes_the_decoded_outcome(media, tmp_path):
    baseline = decode(media['FLAC'])
    assert baseline['accepted'] is True and baseline['output_sha256'], baseline
    for strategy in FLAC_EXPERIMENTS:
        first = replay(variant(media, 'FLAC', strategy, tmp_path), strategy)
        # FFmpeg 9.0.2 accepts the cleared-boundary file but decodes an empty
        # stream; another build may reject it. Both are real outcome changes.
        assert first['accepted'] is False or first['output_sha256'] != baseline['output_sha256'], strategy


def test_aifc_compression_confusion_changes_the_decoded_outcome(media, tmp_path):
    baseline = decode(media['AIFC'])
    assert baseline['accepted'] is True and baseline['output_sha256'], baseline
    first = replay(variant(media, 'AIFC', 'aifc_compression_confusion', tmp_path), 'aifc_compression_confusion')
    assert first['accepted'] is False or first['output_sha256'] != baseline['output_sha256']


def test_mp3_tag_and_frame_mutations_execute_deterministically(media, tmp_path):
    baseline = decode(media['MP3'])
    assert baseline['accepted'] is True, baseline
    for strategy in MP3_EXPERIMENTS:
        assert replay(variant(media, 'MP3', strategy, tmp_path), strategy)['abnormal'] is False, strategy
