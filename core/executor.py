from pathlib import Path
import re
import shlex
import subprocess
import sys

from .paths import rootpath

from .models import Result


def requires_interactive(args):
    if not args:
        return False

    command = Path(args[0]).name

    if command == "sudo":
        return not any(arg in ("-n", "--non-interactive") for arg in args[1:])

    if command in ("su", "passwd", "visudo"):
        return True

    if command in ("bash", "sh") and len(args) > 1:
        path = Path(args[1])

        if not path.is_absolute():
            path = rootpath() / path
                
        if path.is_file():
            pattern = re.compile(r"^# agent:\s*interactive$")
            with path.open(encoding="utf-8") as f:
                return any(pattern.match(l.rstrip("\r\n")) for l in f)

    return False


def validate_host(host):
    if not re.fullmatch(r"(?:[a-zA-Z0-9_.-]+@)?[a-zA-Z0-9_.-]+", host):
        raise ValueError("Invalid SSH host")


def build_ssh_command(host, args, workspace=None, interactive=False):
    validate_host(host)

    command = shlex.join(args)
    if workspace:
        command = f"cd {shlex.quote(workspace)} && {command}"

    return [
        "ssh",
        "-tt" if interactive else "-T",
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=10",
        "--",
        host,
        command,
    ]


def execute(command, timeout=30, host=None, workspace=None):
    try:

        args = shlex.split(command)

        if not args:
            raise ValueError("Empty command")

        interactive = requires_interactive(args)

        if interactive and not sys.stdin.isatty():
            raise ValueError("Interactive terminal required")

        if host:
            args = build_ssh_command(host, args, workspace, interactive)

        result = subprocess.run(
            args,
            shell=False,
            stdin=None if interactive else subprocess.DEVNULL,
            capture_output=not interactive,
            text=True,
            errors="replace",
            timeout=None if interactive else timeout,
            cwd=rootpath(),
        )

        output = "\n".join(
            part.strip()
            for part in (result.stdout, result.stderr)
            if part and part.strip()
        )

        return Result(result.returncode, output)

    except subprocess.TimeoutExpired:
        return Result(124, "Command timed out")

    except (ValueError, OSError) as er:
        return Result(1, str(er))
