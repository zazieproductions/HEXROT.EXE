"""OS sandbox gates. A successful subprocess alone is never called isolation."""
from __future__ import annotations
import os
import platform
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path


def linux_base() -> list[str]:
    bwrap = next((str(Path(p).resolve()) for p in ('/usr/bin/bwrap','/usr/local/bin/bwrap') if Path(p).is_file() and os.access(p,os.X_OK)),None)
    if not bwrap: raise RuntimeError('bubblewrap is not installed')
    args = [bwrap,'--unshare-all','--unshare-user','--unshare-net','--disable-userns','--die-with-parent','--new-session']
    for path in ['/usr','/lib','/lib64','/bin']:
        if Path(path).exists(): args += ['--ro-bind',path,path]
    args += ['--dir','/etc']
    if Path('/etc/ld.so.cache').exists(): args += ['--ro-bind','/etc/ld.so.cache','/etc/ld.so.cache']
    # Debian's shared-library links can resolve through this read-only directory.
    if Path('/etc/alternatives').exists(): args += ['--ro-bind','/etc/alternatives','/etc/alternatives']
    args += ['--proc','/proc','--dev','/dev','--size','16777216','--tmpfs','/tmp','--dir','/input','--chdir','/tmp','--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp']
    return args


def _macos_system_roots() -> list[str]:
    """System paths a deny-by-default process needs to start and map libraries."""
    return ['/usr', '/bin', '/sbin', '/System', '/Library', '/private/var/db/dyld', '/private/etc']


def _macos_read_roots(interpreter: str, executable: str) -> list[str]:
    """Read roots for the worker: system paths, plus the interpreter and decoder installs.

    The interpreter is often a python.org framework or a CI tool cache outside /usr,
    and Homebrew decoders load dylibs from their own prefix. Without these roots the
    worker cannot start inside the sandbox.
    """
    roots = _macos_system_roots()
    for base in (sys.base_prefix, sys.prefix):
        roots.append(str(Path(base).resolve()))
    resolved = str(Path(executable).resolve())
    for prefix in ('/opt/homebrew', '/opt/local', '/usr/local'):
        if resolved == prefix or resolved.startswith(prefix + '/'):
            roots.append(prefix)
    roots.append(str(Path(executable).parent))
    unique = []
    for root in roots:
        if root not in unique:
            unique.append(root)
    return unique


def _macos_write_roots() -> list[str]:
    """The runner captures worker stdout/stderr in a file under the process temp dir."""
    return [str(Path(tempfile.gettempdir()).resolve()), '/dev/null']


def _macos_interpreter_paths(interpreter: str) -> list[str]:
    """Every binary the interpreter needs to exec.

    A python.org framework build runs bin/python, which re-execs
    ``Resources/Python.app/Contents/MacOS/Python``. The app binary needs its own
    exec and read grant or the worker dies with a spawn error.
    """
    paths = [interpreter]
    resolved = str(Path(interpreter).resolve())
    if resolved not in paths:
        paths.append(resolved)
    app = Path(sys.base_prefix) / 'Resources' / 'Python.app' / 'Contents' / 'MacOS' / 'Python'
    if app.is_file() and str(app) not in paths:
        paths.append(str(app))
    return paths


def _macos_self_test_command() -> list[str]:
    """Start the worker interpreter under the real worker profile.

    A probe binary that is not the worker interpreter cannot show that the worker
    itself starts inside the profile, so the self-test runs the same command shape.
    """
    interpreter = str(Path(sys.executable).resolve())
    supervisor = Path(__file__).with_name('supervisor.py').resolve()
    profile = _macos_worker_profile(interpreter, interpreter, Path('/dev/null'), supervisor)
    return ['/usr/bin/sandbox-exec', '-p', profile, interpreter, '-I', '-S',
            '-c', 'import sys; sys.exit(0)']


def _macos_worker_profile(interpreter: str, executable: str, input_file: Path, supervisor: Path) -> str:
    """Deny-by-default Seatbelt profile for actual decoder execution.

    This profile is intentionally restrictive:
    - Exec is allowlisted to the interpreter and the decoder only. Fork is granted so the
      supervisor can spawn that one decoder; every other exec is still denied.
    - File reads are limited to system paths, the interpreter and decoder installs, /dev/null,
      the input file, and the supervisor script.
    - No network and no mach-bootstrap by default.
    - Writes are limited to /dev/null and the process temp dir, where the runner keeps the
      worker's stdout/stderr capture file.
    - No access to user home, ~/.ssh, browser data, or arbitrary paths.

    NOTE: sandbox-exec is deprecated by Apple. The self-test alone does not establish
    robust isolation. Decoder execution remains gated by self-test success.
    """
    def quote(value: str) -> str: return '"' + value.replace('\\','\\\\').replace('"','\\"') + '"'
    reads = ''.join(f'(subpath {quote(root)})' for root in _macos_read_roots(interpreter, executable))
    writes = ''.join(f'(subpath {quote(root)})' for root in _macos_write_roots())
    interpreters = _macos_interpreter_paths(interpreter)
    # dyld stats the root directory while mapping, and the interpreter and C
    # runtime probe /dev/dtracehelper. Denying either aborts the worker with SIGABRT.
    read_literals = ''.join(f'(literal {quote(path)})' for path in (
        '/', '/dev/null', '/dev/random', '/dev/urandom', '/dev/dtracehelper',
        executable, str(supervisor), str(input_file), str(Path(input_file).resolve()), *interpreters))
    exec_literals = ''.join(f'(literal {quote(path)})' for path in (*interpreters, executable))
    return ('(version 1)(deny default)'
            f'(allow process-exec {exec_literals})'
            '(allow process-fork)'
            '(allow sysctl-read)'
            f'(allow file-read* {reads} {read_literals})'
            f'(allow file-write* {writes} (literal "/dev/dtracehelper"))')


@lru_cache(maxsize=1)
def isolation_status() -> dict:
    system = platform.system()
    try:
        if system == 'Linux':
            proc = subprocess.run(linux_base()+['/usr/bin/true'], capture_output=True, timeout=5)
            if proc.returncode != 0:
                return {'available':False,'mechanism':'bubblewrap','egress':'unavailable','reason':'Sandbox self-test failed: '+proc.stderr.decode(errors='replace')[:250]}
            return {'available':True,'mechanism':'bubblewrap (network namespace)','egress':'blocked','reason':'Sandbox self-test passed; workers have no host home mount or network namespace access.'}
        if system == 'Darwin':
            tool = '/usr/bin/sandbox-exec'
            if not Path(tool).is_file(): return {'available':False,'mechanism':'macOS sandbox-exec','egress':'unavailable','reason':'sandbox-exec is unavailable on this macOS installation.'}
            proc = subprocess.run(_macos_self_test_command(),capture_output=True,timeout=10)
            if proc.returncode != 0:
                detail=(proc.stderr or proc.stdout).decode(errors='replace').strip()[:250] or f'exit {proc.returncode}'
                return {'available':False,'mechanism':'macOS sandbox-exec','egress':'unavailable','reason':'Sandbox self-test failed: '+detail}
            return {'available':True,'mechanism':'macOS sandbox-exec (experimental, unverified on Apple Silicon)','egress':'blocked','reason':'Sandbox self-test passed with deny-by-default profile; network and non-allowlisted file access are denied. This is not independently validated — use a disposable VM for high-risk files.'}
        return {'available':False,'mechanism':'none','egress':'unavailable','reason':'Only Linux bubblewrap and macOS sandbox-exec are supported.'}
    except (OSError, subprocess.TimeoutExpired, RuntimeError) as exc:
        return {'available':False,'mechanism':'OS sandbox','egress':'unavailable','reason':f'Sandbox self-test failed: {exc}'}


def isolated_command(input_file: Path, decoder_command: list[str], memory_mb: int = 1024, timeout: float = 5.0) -> tuple[list[str], list[str]]:
    status = isolation_status()
    if not status['available']: raise RuntimeError(status['reason'])
    if not (128 <= memory_mb <= 2048 and 0.25 <= timeout <= 30):
        raise ValueError('Decoder worker limits are outside permitted bounds')
    supervisor = Path(__file__).with_name('supervisor.py').resolve()
    # Set rlimits in the supervisor, not via subprocess.Popen(preexec_fn):
    # preexec_fn can deadlock when the API uses worker threads.
    worker_args = ['--hexrot-memory-mb', str(memory_mb), '--hexrot-timeout', str(timeout), '--', *decoder_command]
    if platform.system() == 'Linux':
        cmd = linux_base() + ['--dir','/worker','--ro-bind',str(supervisor),'/worker/supervisor.py',
                              '--ro-bind',str(input_file),'/input/audio','--','/usr/bin/python3','-I','-S','/worker/supervisor.py',*worker_args]
        safe = ['<INPUT>' if x == str(input_file) else '<SUPERVISOR>' if x == str(supervisor) else x for x in cmd]
        return cmd,safe
    interpreter = str(Path(sys.executable).resolve())
    executable = decoder_command[0]
    profile = _macos_worker_profile(interpreter, executable, input_file, supervisor)
    actual = ['/usr/bin/sandbox-exec','-p',profile,interpreter,'-I','-S',str(supervisor),*worker_args]
    safe = [x.replace(str(input_file),'<INPUT>').replace(str(supervisor),'<SUPERVISOR>') for x in actual]
    return actual,safe
