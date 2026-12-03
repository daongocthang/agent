import shutil
import subprocess
import xml.etree.ElementTree as ET


def check_requirements():
    requirements = {"nmap": "nmap", "ssh": "openssh-client", "ip": "iproute2"}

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


def get_subnets():
    output = subprocess.check_output(
        ["ip", "-4", "route", "show", "scope", "link"], text=True
    )

    return list(
        dict.fromkeys(l.split()[0] for l in output.splitlines() if "/" in l.split()[0])
    )


def scan():
    if not check_requirements():
        return 1

    try:
        subnets = get_subnets()

        if not subnets:
            print("⊘ No local network found")
            return 1

        print(f"Scanning: {', '.join(subnets)}")

        output = subprocess.check_output(
            [
                "nmap",
                "-sT",
                "-Pn",
                "-sV",
                "--version-light",
                "-p",
                "22",
                "--open",
                "-oX",
                "-",
                *subnets,
            ],
            text=True,
        )
        root = ET.fromstring(output)

        print(f"{'HOST':<24} {'IPv4':<16} SSH")
        print("-" * 52)

        count = 0
        for host in root.findall("host"):
            port = host.find("ports/port")
            if port is None:
                continue

            service = port.find("service")
            if service is None or service.get("name") != "ssh":
                continue

            address = host.find("address[@addrtype='ipv4']")
            if address is None:
                continue

            hostname = host.find("hostnames/hostname")

            ip = address.get("addr")
            name = hostname.get("name") if hostname is not None else "unknown"

            print(f"{name:<24} {ip:<16} ✔ Open")
            count += 1

        print("-" * 52)
        print(f"Found: {count}")

        return 0

    except FileNotFoundError as e:
        print(f"✘ Missing command: {e.filename}")
        return 1
    except (subprocess.CalledProcessError, ET.ParseError) as e:
        print("✘ Scan failed")
        return 1
