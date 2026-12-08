from pathlib import Path
import pytest
from backend.parsers.audio import analyze
import struct
from backend.mutation.engine import (MutationError, generate, generate_batch, generate_batch_report,
                                      STRATEGIES, BOUNDARY_STRATEGIES)

FIX = Path(__file__).parents[1] / 'fixtures' / 'reference.wav'


def test_deterministic_strategies_and_exact_edit_offsets():
    data=FIX.read_bytes(); analysis=analyze(FIX,FIX.name)
    strategies=['header_boundary','chunk_length','truncation','duplicate_metadata','metadata_value','signature','trailing','chunk_order','seeded_bytes']
    for index,strategy in enumerate(strategies):
        first,history=generate(data,analysis,strategy,123,index)
        second,again=generate(data,analysis,strategy,123,index)
        assert first == second and history == again and first != data
        assert history['edits'] and all(0 <= edit['offset'] <= len(data) for edit in history['edits'])
        assert all(edit['before_sha256'] and edit['after_sha256'] for edit in history['edits'])
    assert FIX.read_bytes() == data


def test_limits_and_inapplicable_strategies():
    data=FIX.read_bytes(); analysis=analyze(FIX,FIX.name)
    with pytest.raises(MutationError): generate(data,analysis,'trailing',1,0,limit=len(data))
    with pytest.raises(MutationError): generate(data,analysis,'invalid_encoding',1,0)
    with pytest.raises(MutationError): generate(data,analysis,'seeded_bytes',1,0,region='not-a-region')


def test_duplicate_metadata_produces_real_duplicate(tmp_path):
    original=FIX.read_bytes(); analysis=analyze(FIX,FIX.name)
    variant,_=generate(original,analysis,'duplicate_metadata',5,0)
    path=tmp_path/'variant.wav';path.write_bytes(variant)
    result=analyze(path,path.name)
    assert any(h['kind']=='Duplicate metadata' for h in result['heuristics'])


def test_invalid_id3_encoding_marker(tmp_path):
    import struct
    # A complete ID3v2.3 text frame and a minimal MPEG-looking payload.
    frame=b'TIT2'+struct.pack('>I',5)+b'\0\0'+b'\x03text'
    tag=b'ID3\x03\0\0'+bytes([0,0,0,len(frame)])+frame+b'\xff\xfb\x90\x64'+bytes(100)
    path=tmp_path/'tag.mp3';path.write_bytes(tag)
    analysis=analyze(path,path.name)
    mutated,history=generate(tag,analysis,'invalid_encoding',9,0)
    output=tmp_path/'invalid.mp3';output.write_bytes(mutated)
    result=analyze(output,output.name)
    assert history['edits'][0]['offset']==20
    assert any(h['kind']=='Invalid ID3 text encoding marker' for h in result['heuristics'])


def test_metadata_size_is_bounded_and_reproducible(tmp_path):
    data=FIX.read_bytes(); analysis=analyze(FIX,FIX.name); lengths=set()
    for seed in range(20):
        variant,history=generate(data,analysis,'metadata_value',seed,0,metadata_size=8192)
        path=tmp_path/f'{seed}.wav';path.write_bytes(variant)
        result=analyze(path,path.name)
        field=next(m for m in result['metadata'] if m['key']=='INAM')
        lengths.add(field['byte_length'])
        assert history['metadata_size']==8192
    assert lengths=={0,8192}


# --- v0.2.0 mutation engine tests ---

def test_boundary_strategies_are_available():
    """All boundary-value strategies should be in the strategy list."""
    for strategy in ('boundary_min', 'boundary_max', 'boundary_off_by_one',
                     'zero_length_field', 'max_syncsafe', 'negative_duration'):
        assert strategy in STRATEGIES


def test_boundary_min_produces_valid_mutation():
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    mutated, history = generate(data, analysis, 'boundary_min', 42, 0)
    assert mutated != data
    assert history['strategy'] == 'boundary_min'
    assert history['edits']
    assert history['original_sha256'] == history['reproduction_inputs']['original_sha256']


def test_boundary_max_inflates_container():
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    mutated, history = generate(data, analysis, 'boundary_max', 42, 0)
    assert mutated != data
    # Container size at offset 4 should be larger than original
    assert int.from_bytes(mutated[4:8], 'little') > int.from_bytes(data[4:8], 'little')


def test_boundary_off_by_one():
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    mutated, history = generate(data, analysis, 'boundary_off_by_one', 42, 0)
    assert mutated != data
    assert history['edits'][0]['description'].endswith('(off-by-one)')


def test_zero_length_field_strategy():
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    mutated, history = generate(data, analysis, 'zero_length_field', 42, 0)
    assert mutated != data
    # The fmt chunk size should be zero
    fmt_offset = data.find(b'fmt ')
    assert fmt_offset >= 0
    assert int.from_bytes(mutated[fmt_offset+4:fmt_offset+8], 'little') == 0


def test_negative_duration_strategy(tmp_path):
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    mutated, history = generate(data, analysis, 'negative_duration', 42, 0)
    assert mutated != data
    # Assert the semantic outcome through the parser, not a raw offset: the fmt
    # body fields are wFormatTag(+0) nChannels(+2) nSamplesPerSec(+4)
    # nAvgBytesPerSec(+8) nBlockAlign(+12) wBitsPerSample(+14) after the 8-byte
    # chunk header, so the sample rate lives at chunk offset + 12.
    fmt_offset = data.find(b'fmt ')
    assert fmt_offset >= 0
    assert int.from_bytes(mutated[fmt_offset+12:fmt_offset+16], 'little') == 0
    assert int.from_bytes(mutated[fmt_offset+16:fmt_offset+20], 'little') == int.from_bytes(data[fmt_offset+16:fmt_offset+20], 'little')
    variant = tmp_path / 'rate-zero.wav'
    variant.write_bytes(mutated)
    parsed = analyze(variant, variant.name)
    assert parsed['facts']['sample_rate'] == 0
    # AIFF: numSampleFrames begins two bytes into the COMM body, after channels.
    aiff = Path(__file__).parents[1] / 'fixtures' / 'reference.aiff'
    aiff_data = aiff.read_bytes(); aiff_analysis = analyze(aiff, aiff.name)
    aiff_mutated, _ = generate(aiff_data, aiff_analysis, 'negative_duration', 42, 0)
    comm = next(c for c in aiff_analysis['chunks'] if c['name'] == 'COMM')
    frames = aiff_mutated[comm['offset']+10:comm['offset']+14]
    assert frames == b'\x00\x00\x00\x00'
    assert aiff_mutated != aiff_data


def test_boundary_strategies_fail_gracefully_on_mp3(tmp_path):
    """Boundary strategies that need WAV structure should raise MutationError for MP3."""
    import struct
    frame = b'TIT2' + struct.pack('>I', 5) + b'\0\0' + b'\x03text'
    tag = b'ID3\x03\0\0' + bytes([0,0,0,len(frame)]) + frame + b'\xff\xfb\x90\x64' + bytes(100)
    # Write to a real temp file so analyze() can read it
    mp3_path = tmp_path / 'test.mp3'
    mp3_path.write_bytes(tag)
    analysis = analyze(mp3_path, mp3_path.name)
    assert analysis['format'] == 'MP3'
    # boundary_min, boundary_max require WAV/AIFF/FLAC chunks
    with pytest.raises(MutationError):
        generate(tag, analysis, 'boundary_min', 1, 0)
    with pytest.raises(MutationError):
        generate(tag, analysis, 'boundary_max', 1, 0)
    # zero_length_field works with MP3 (sets ID3 tag size to zero), but boundary_off_by_one needs WAV
    with pytest.raises(MutationError):
        generate(tag, analysis, 'boundary_off_by_one', 1, 0)
    # negative_duration needs WAV/AIFF format
    with pytest.raises(MutationError):
        generate(tag, analysis, 'negative_duration', 1, 0)


def test_generate_batch_deduplication():
    """Batch generation with deduplication should skip duplicate hashes."""
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    # Use a single strategy that's deterministic: same seed + index always produces same output
    results = generate_batch(data, analysis, 5, 42, ['signature'], deduplicate=True)
    # signature always replaces first 4 bytes with 'XROT' — all 5 would be identical
    assert len(results) == 1  # Only the first one survives dedup


def test_generate_batch_without_deduplication():
    """Without deduplication, all requested mutations are produced."""
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    results = generate_batch(data, analysis, 3, 42, ['signature'], deduplicate=False)
    assert len(results) == 3


def test_generate_batch_mixed_strategies():
    """Mixed strategies should cycle correctly."""
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    results = generate_batch(data, analysis, 6, 42, ['header_boundary', 'truncation'], deduplicate=False)
    assert len(results) == 6
    strategies_used = [h['strategy'] for _, h in results]
    assert strategies_used == ['header_boundary', 'truncation', 'header_boundary', 'truncation', 'header_boundary', 'truncation']


def test_mutation_history_contains_reproduction_inputs():
    """Every mutation history must contain enough information to reproduce."""
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    mutated, history = generate(data, analysis, 'header_boundary', 7, 3)
    assert 'reproduction_inputs' in history
    ri = history['reproduction_inputs']
    assert ri['seed'] == 7
    assert ri['strategy'] == 'header_boundary'
    assert ri['index'] == 3
    assert ri['original_sha256'] == history['original_sha256']
    # Verify reproducibility using the recorded inputs
    replay, replay_history = generate(data, analysis, ri['strategy'], ri['seed'], ri['index'],
                                       ri['size_limit'], ri['region'], ri['metadata_size'])
    assert replay == mutated


def test_original_file_preserved():
    """Mutation must never modify the original bytes."""
    original = FIX.read_bytes()
    original_hash = original.hex()
    analysis = analyze(FIX, FIX.name)
    for i, strategy in enumerate(['header_boundary', 'chunk_length', 'truncation', 'signature', 'trailing']):
        generate(original, analysis, strategy, 99, i)
    assert FIX.read_bytes().hex() == original_hash


# --- Adversarial decoder-facing experiments ---

def minimal_flac(rate=8000, channels=1, bits=16, samples=2000):
    packed = (rate << 44) | ((channels - 1) << 41) | ((bits - 1) << 36) | samples
    streaminfo = (struct.pack('>HH', 16, 16) + b'\x00'*3 + b'\x00'*3
                  + packed.to_bytes(8, 'big') + b'\x00'*16)
    assert len(streaminfo) == 34
    return b'fLaC' + bytes([0x80]) + len(streaminfo).to_bytes(3, 'big') + streaminfo


def minimal_mp3():
    frame = b'TIT2' + struct.pack('>I', 5) + b'\x00\x00' + b'\x03text'
    return b'ID3\x03\x00\x00' + bytes([0, 0, 0, len(frame)]) + frame + b'\xff\xfb\x90\x64' + bytes(100)


def minimal_aifc():
    aiff = (FIX.parent / 'reference.aiff').read_bytes()
    comm = aiff.find(b'COMM')
    rate = aiff[comm+8+8:comm+8+18]
    body = struct.pack('>hIh', 1, 8000, 16) + rate + b'NONE' + b'\x04PCM '
    return b'FORM' + (len(body)+12).to_bytes(4, 'big') + b'AIFC' + b'COMM' + len(body).to_bytes(4, 'big') + body


def test_adversarial_strategies_are_registered():
    adversarial = ('fmt_codec_confusion', 'fmt_block_align_zero', 'fmt_short_declared',
                   'channel_count_zero', 'id3_frame_overflow', 'id3_unsync_flag',
                   'flac_streaminfo_extreme', 'flac_last_block_clear',
                   'aifc_compression_confusion', 'mp3_frame_header_scrub')
    assert len(adversarial) == 10
    assert set(adversarial) <= set(STRATEGIES)


def test_wav_decoder_dispatch_experiments(tmp_path):
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    fmt_offset = data.find(b'fmt ')
    cases = {
        'fmt_codec_confusion': (fmt_offset+8, 2),
        'fmt_block_align_zero': (fmt_offset+8+12, 2),
        'fmt_short_declared': (fmt_offset+4, 4),
        'channel_count_zero': (fmt_offset+8+2, 2),
    }
    for strategy, (offset, length) in cases.items():
        mutated, history = generate(data, analysis, strategy, 42, 0)
        assert mutated != data and history['edits']
        assert mutated[offset:offset+length] != data[offset:offset+length], strategy
        replay, _ = generate(data, analysis, strategy, 42, 0)
        assert replay == mutated, strategy
        target = tmp_path / f'{strategy}.wav'; target.write_bytes(mutated)
        assert analyze(target, target.name)['format'] == 'WAV'
    block_align = generate(data, analysis, 'fmt_block_align_zero', 42, 0)[0]
    assert block_align[fmt_offset+8+12:fmt_offset+8+14] == b'\x00\x00'
    short = generate(data, analysis, 'fmt_short_declared', 42, 0)[0]
    assert int.from_bytes(short[fmt_offset+4:fmt_offset+8], 'little') == 12
    channels = generate(data, analysis, 'channel_count_zero', 42, 0)[0]
    assert channels[fmt_offset+10:fmt_offset+12] == b'\x00\x00'


def test_aifc_compression_confusion(tmp_path):
    raw = minimal_aifc(); path = tmp_path / 'sample.aifc'; path.write_bytes(raw)
    analysis = analyze(path, path.name)
    assert analysis['format'] == 'AIFC'
    mutated, history = generate(raw, analysis, 'aifc_compression_confusion', 7, 0)
    comm = next(c for c in analysis['chunks'] if c['name'] == 'COMM')
    offset = comm['offset'] + 8 + 18
    assert mutated[offset:offset+4] != raw[offset:offset+4]
    assert history['edits'][0]['offset'] == offset
    target = tmp_path / 'mutated.aifc'; target.write_bytes(mutated)
    assert analyze(target, target.name)['format'] == 'AIFC'


def test_flac_metadata_experiments(tmp_path):
    raw = minimal_flac(); path = tmp_path / 'sample.flac'; path.write_bytes(raw)
    analysis = analyze(path, path.name)
    assert analysis['format'] == 'FLAC' and analysis['facts']['sample_rate'] == 8000
    extreme, history = generate(raw, analysis, 'flac_streaminfo_extreme', 3, 0)
    block = next(c for c in analysis['chunks'] if c['name'] == 'STREAMINFO')
    assert extreme[block['offset']+14:block['offset']+22] == b'\xff'*8
    target = tmp_path / 'extreme.flac'; target.write_bytes(extreme)
    result = analyze(target, target.name)
    assert result['facts']['sample_rate'] == (1 << 20) - 1
    assert result['facts']['channels'] == 8 and result['facts']['bit_depth'] == 32
    cleared, _ = generate(raw, analysis, 'flac_last_block_clear', 3, 0)
    assert cleared[block['offset']] & 0x80 == 0
    target = tmp_path / 'cleared.flac'; target.write_bytes(cleared)
    assert analyze(target, target.name)['format'] == 'FLAC'


def test_mp3_frame_experiments(tmp_path):
    raw = minimal_mp3(); path = tmp_path / 'sample.mp3'; path.write_bytes(raw)
    analysis = analyze(path, path.name)
    assert analysis['format'] == 'MP3'
    overflow, history = generate(raw, analysis, 'id3_frame_overflow', 5, 0)
    frame = next(c for c in analysis['chunks'] if c['name'] == 'TIT2')
    assert overflow[frame['offset']+4:frame['offset']+8] == b'\x7f\xff\xff\xff'
    target = tmp_path / 'overflow.mp3'; target.write_bytes(overflow)
    assert analyze(target, target.name)['format'] == 'MP3'
    unsync, _ = generate(raw, analysis, 'id3_unsync_flag', 5, 0)
    assert unsync[5] & 0x80
    target = tmp_path / 'unsync.mp3'; target.write_bytes(unsync)
    assert analyze(target, target.name)['format'] == 'MP3'
    scrub, history = generate(raw, analysis, 'mp3_frame_header_scrub', 5, 0)
    audio = next(c for c in analysis['chunks'] if c['name'] == 'MPEG FRAMES')
    start = audio.get('audio_offset', audio['offset'])
    assert scrub[start:start+4] != raw[start:start+4]
    assert history['edits'][0]['offset'] == start + 2
    target = tmp_path / 'scrub.mp3'; target.write_bytes(scrub)
    assert analyze(target, target.name)['format'] == 'MP3'


def test_adversarial_strategies_reject_wrong_containers():
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    for strategy in ('aifc_compression_confusion', 'id3_frame_overflow', 'id3_unsync_flag',
                     'flac_streaminfo_extreme', 'flac_last_block_clear', 'mp3_frame_header_scrub'):
        with pytest.raises(MutationError):
            generate(data, analysis, strategy, 1, 0)


def test_batch_report_keeps_skips_visible():
    data = FIX.read_bytes(); analysis = analyze(FIX, FIX.name)
    outputs, skipped = generate_batch_report(data, analysis, 2, 1, ['invalid_encoding', 'signature'])
    assert len(outputs) == 1 and outputs[0][1]['strategy'] == 'signature'
    assert skipped == [{'index': 0, 'strategy': 'invalid_encoding',
                        'reason': 'An ID3v2 text frame is required'}]
    empty, all_skipped = generate_batch_report(data, analysis, 1, 1, ['invalid_encoding'])
    assert empty == [] and len(all_skipped) == 1
