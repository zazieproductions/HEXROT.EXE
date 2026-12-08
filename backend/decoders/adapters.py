"""Fixed decoder adapters. No user-controlled executable or shell syntax."""
from __future__ import annotations
import re
import subprocess
import os
import time
from pathlib import Path

ADAPTERS = {
    'ffmpeg': {'executable':'ffmpeg', 'version_args':['-version'], 'label':'FFmpeg'},
    'ffprobe': {'executable':'ffprobe', 'version_args':['-version'], 'label':'ffprobe'},
    'sndfile-info': {'executable':'sndfile-info', 'version_args':['--version'], 'label':'libsndfile / sndfile-info'},
}


def executable_for(name: str) -> str | None:
    """Resolve only fixed tool names in fixed system/package-manager directories."""
    if name not in {item['executable'] for item in ADAPTERS.values()}:
        return None
    for directory in ('/usr/bin', '/usr/local/bin', '/opt/homebrew/bin', '/opt/local/bin'):
        candidate = Path(directory) / name
        if candidate.is_file() and os.access(candidate, os.X_OK):
            resolved = candidate.resolve()
            if any(str(resolved).startswith(root + '/') for root in ('/usr', '/opt/homebrew', '/opt/local')):
                return str(resolved)
    return None


INVENTORY_TTL_SECONDS = 30.0
_inventory_cache: tuple[float, list[dict]] | None = None


def inventory() -> list[dict]:
    """Return decoder availability, probing at most once per TTL window.

    `/api/health` is polled every 15 s and every decoder execution previously
    spawned a version probe for each adapter. Cache the probe result; callers
    get a fresh copy so they cannot mutate the cached records.
    """
    global _inventory_cache
    now = time.monotonic()
    if _inventory_cache and now - _inventory_cache[0] < INVENTORY_TTL_SECONDS:
        return [dict(item) for item in _inventory_cache[1]]
    result = _probe_inventory()
    _inventory_cache = (now, result)
    return [dict(item) for item in result]


def _probe_inventory() -> list[dict]:
    result = []
    for key, adapter in ADAPTERS.items():
        path = executable_for(adapter['executable'])
        version = None
        if path:
            try:
                if key == 'sndfile-info':
                    import ctypes
                    import ctypes.util
                    # The CLI reports no version flag, so read it from the installed
                    # library instead. This is the linked library's version, which is
                    # the same package the sndfile-info binary ships with.
                    library_name = ctypes.util.find_library('sndfile')
                    if not library_name:
                        raise OSError('libsndfile shared library not found')
                    library = ctypes.CDLL(library_name)
                    library.sf_version_string.restype = ctypes.c_char_p
                    version = library.sf_version_string().decode('utf-8', 'replace')
                else:
                    proc = subprocess.run([path, *adapter['version_args']], capture_output=True, text=True, timeout=2, env={'PATH':'/usr/bin:/bin:/opt/homebrew/bin'})
                    version = (proc.stdout or proc.stderr).splitlines()[0][:200]
            except (OSError, subprocess.TimeoutExpired, TypeError, AttributeError): version = 'Version unavailable'
        result.append({'id':key,'label':adapter['label'],'available':bool(path),'version':version})
    return result


def command(decoder: str, input_path: str) -> list[str]:
    if decoder not in ADAPTERS: raise ValueError('Decoder is not allowlisted')
    executable = executable_for(ADAPTERS[decoder]['executable'])
    if not executable: raise ValueError(f'{decoder} is not installed')
    if decoder == 'ffmpeg':
        return [executable,'-v','warning','-nostdin','-threads','1','-i',input_path,'-map','0:a:0','-f','hash','-hash','sha256','-']
    if decoder == 'ffprobe':
        return [executable,'-v','error','-show_entries','format=duration:stream=codec_name,sample_rate,channels,bits_per_sample,duration','-of','json',input_path]
    return [executable,input_path]


def interpret(decoder: str, stdout: str) -> dict:
    result: dict = {'duration':None,'channels':None,'sample_rate':None,'output_sha256':None}
    if decoder == 'ffmpeg':
        match = re.search(r'SHA256=([0-9a-fA-F]{64})', stdout)
        if match: result['output_sha256'] = match.group(1).lower()
    elif decoder == 'ffprobe':
        import json
        try:
            data = json.loads(stdout)
            stream = next((s for s in data.get('streams',[]) if 'channels' in s), {})
            result['channels'] = stream.get('channels')
            if stream.get('sample_rate'): result['sample_rate'] = int(stream['sample_rate'])
            duration = stream.get('duration') or data.get('format',{}).get('duration')
            if duration not in (None, 'N/A'): result['duration'] = float(duration)
        except (ValueError, TypeError, AttributeError): pass
    elif decoder == 'sndfile-info':
        for key, pattern in [('channels', r'Channels\s*:\s*(\d+)'), ('sample_rate', r'Sample Rate\s*:\s*(\d+)')]:
            match = re.search(pattern, stdout, re.I)
            if match: result[key] = int(match.group(1))
        match = re.search(r'Duration\s*:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', stdout)
        if match: result['duration'] = int(match.group(1))*3600 + int(match.group(2))*60 + float(match.group(3))
    return result


# FFmpeg logs skipped or corrupt input — often only as warnings — but still exits 0
# with a hash of the decodable prefix, so its exit status alone is not acceptance.
_DAMAGED_INPUT = re.compile(
    r'(?i)(?:Packet corrupt|Error while decoding stream|Error submitting packet to decoder|Header missing'
    r'|Failed to read frame size|invalid frame header|corrupt decoded frame'
    r'|skipping \d+ bytes of junk|Truncating packet of size)'
)


def accepted(decoder: str, exit_code: int, stdout: str, stderr: str) -> bool | None:
    """Exit zero is not a clean decode: FFmpeg and sndfile-info both report damage in text."""
    if exit_code != 0:
        return False
    if decoder == 'ffmpeg':
        return not _DAMAGED_INPUT.search(stderr)
    if decoder == 'sndfile-info':
        output = stdout + '\n' + stderr
        if re.search(r'(?im)^Error\s*:\s*Not able to open input file', output) or 'Format not recognised.' in output:
            return False
        if re.search(r'(?im)^\s*Sample Rate\s*:\s*\d+', output) and re.search(r'(?im)^\s*Channels\s*:\s*\d+', output):
            return True
        return None
    return True
