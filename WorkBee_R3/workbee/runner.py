import os
import selectors
import shutil
import signal
import subprocess
import time
import uuid

ALLOWED = {"python3", "python", "pytest", "gcc", "g++", "clang", "zig", "make", "cmake", "ctest", "bash", "sh", "cat", "ls", "wc", "sha256sum"}


def validate_argv(argv):
    if not isinstance(argv, list) or not 1 <= len(argv) <= 64 or any(not isinstance(a,str) or len(a)>4000 or "\x00" in a for a in argv):
        raise ValueError("EXEC tarvitsee argv-listan")
    if argv[0] not in ALLOWED:
        raise ValueError("Ohjelma ei ole sallittu")
    return argv


def capture(cmd, timeout, stop, env=None, cleanup=None):
    if stop():
        raise InterruptedError("STOP")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, start_new_session=True, env=env)
    output = bytearray()
    reason = None
    deadline = time.monotonic() + timeout
    try:
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout, selectors.EVENT_READ)
            while sel.get_map() or p.poll() is None:
                if stop():
                    reason = "STOP"
                    break
                if time.monotonic() > deadline:
                    reason = "TIMEOUT"
                    break
                for key, _ in sel.select(0.1):
                    chunk = os.read(key.fd, 8192)
                    if not chunk:
                        sel.unregister(key.fileobj)
                    else:
                        output.extend(chunk[:max(0, 32768-len(output))])
                        if len(output) >= 32768:
                            reason = "OUTPUT_LIMIT"
                            break
                if reason:
                    break
        if reason:
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
        p.wait(timeout=5)
    finally:
        if p.poll() is None:
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            p.wait()
        p.stdout.close()
        if cleanup:
            cleanup()
    return {"exit_code": p.returncode, "reason": reason, "output": output.decode("utf-8", "replace")}


class PodmanRunner:
    def __init__(self, cfg, stop):
        self.cfg, self.stop = cfg, stop
        self.binary = shutil.which("podman")
        if not self.binary or os.getuid() == 0:
            raise RuntimeError("Tarvitaan rootless Podman (ei sudoa)")
        self.env = {k: v for k,v in os.environ.items() if k in
                    ("PATH","HOME","USER","LOGNAME","XDG_RUNTIME_DIR","XDG_CONFIG_HOME","XDG_DATA_HOME","LANG","LC_ALL","DBUS_SESSION_BUS_ADDRESS")}
        info = subprocess.run([self.binary,"--remote=false","info","--format","{{.Host.Security.Rootless}}"],
                              env=self.env, capture_output=True, text=True, timeout=30)
        if info.returncode or info.stdout.strip().lower() != "true":
            raise RuntimeError("Podman ei ole rootless")
        image = cfg["container_image"]
        if not image or image.startswith("-") or any(c.isspace() for c in image):
            raise ValueError("Virheellinen konttikuva")
        check = subprocess.run([self.binary,"--remote=false","image","exists",image], env=self.env, timeout=30)
        if check.returncode:
            raise RuntimeError("Konttikuva puuttuu; lataa itse ensin podman pull " + image)

    def run(self, root, argv):
        validate_argv(argv)
        name = "workbee-" + uuid.uuid4().hex
        if ":" in str(root):
            raise ValueError("Kansion polussa ei saa olla kaksoispistettä")
        cmd = [self.binary, "--remote=false", "run", "--rm", "--name", name,
               "--pull=never", "--network=none", "--read-only", "--cap-drop=ALL",
               "--security-opt=no-new-privileges", "--userns=keep-id",
               "--user", f"{os.getuid()}:{os.getgid()}", "--pids-limit=64",
               "--memory", str(self.cfg["memory_mb"])+"m", "--cpus", str(self.cfg["cpus"]),
               "--http-proxy=false", "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m",
               "--ulimit", "fsize=67108864:67108864", "--volume", str(root.resolve())+":/work:ro,Z",
               "--workdir", "/work", "--env", "PYTHONDONTWRITEBYTECODE=1",
               "--env", "HOME=/tmp", "--entrypoint", argv[0],
               self.cfg["container_image"], *argv[1:]]
        def cleanup():
            try:
                subprocess.run([self.binary, "--remote=false", "rm", "--ignore", "-f", name],
                               env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15, check=True)
            except (OSError, subprocess.SubprocessError):
                raise RuntimeError("Kontin siivous epäonnistui: " + name)
        return capture(cmd, self.cfg["test_timeout_seconds"], self.stop, self.env, cleanup)


class DemoRunner:
    """No arbitrary code execution in offline simulation."""
    def __init__(self, stop):
        self.stop = stop

    def run(self, root, argv):
        validate_argv(argv)
        if self.stop():
            raise InterruptedError("STOP")
        if argv != ["python3","demo.py"] or (root/"demo.py").read_text() != "assert sum([2, 3]) == 5\nprint('WORKBEE_OK')\n":
            raise ValueError("Demo sallii vain sisäänrakennetun testin")
        # Execute a trusted fixed literal, not a supplied file or model command.
        import sys
        return capture([sys.executable,"-I","-c","assert sum([2,3]) == 5; print('WORKBEE_OK')"], 5, self.stop)
