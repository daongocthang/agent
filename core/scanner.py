from concurrent.futures import ThreadPoolExecutor
import ipaddress
import shutil
import socket
import subprocess

from .reporter import report_scan


def check_requirements():
    requirements = {"ssh": "openssh-client"}

    missing = []
    for cmd, pkg in requirements.items():
        if shutil.which(cmd) is None:
            print(f"✘ Missing: {cmd}")
            missing.append(pkg)

    if missing:
        print("\nInstall required packages:")
        print(f"  sudo apt install -y {' '.join(missing)}")
        return False

    return True


def get_local_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]


def get_subnets():
    return ipaddress.ip_network(f"{get_local_ip()}/24", strict=False)


def check_host(ip):
    ip = str(ip)

    try:
        with socket.create_connection((ip, 22), timeout=0.5) as sock:
            sock.settimeout(1)
            banner = sock.recv(256)

            if not banner.startswith(b"SSH-"):
                return None
    except OSError:
        return None
    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except OSError:
        hostname = "unknown"

    return hostname, ip


def scan(subnet=None, users: list[str] | None = None):
    if users and not check_requirements():
        return 1

    try:
        network = (
            ipaddress.ip_network(subnet, strict=False) if subnet else get_subnets()
        )
        if network.version != 4 or network.num_addresses > 1024:
            print("✘ Unsupported network")
            return 1

    except (OSError, ValueError) as e:
        print("✘ Cannot determine local network")
        return 1

    print(f"\nScanning: {network}\n")

    results: dict[str, str] = {}

    with ThreadPoolExecutor(max_workers=32) as pool:
        for result in pool.map(check_host, network.hosts()):
            if result is None:
                continue

            _, ip = result
            if not users:
                results[ip] = "available"
                continue

            for user in users:
                host = f"{user}@{ip}"
                if host not in results:
                    results[host] = check_auth(host)

    report_scan(results)
    return 0


def check_auth(host: str) -> bool:
    try:
        result = subprocess.run(
            [
                "ssh",
                "-T",
                "-o",
                "BatchMode=yes",
                "-o",
                "PreferredAuthentications=publickey",
                "-o",
                "StrictHostKeyChecking=yes",
                "-o",
                "ConnectTimeout=3",
                "--",
                host,
                "true",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5,
        )

        if result.returncode == 0:
            return "authorized"

        error = result.stderr.lower()

        if "permission denied" in error:
            return "denied"

        if "host key verification failed" in error:
            return "unknown"

        return "error"
    except (OSError, subprocess.TimeoutExpired):
        return "error"
