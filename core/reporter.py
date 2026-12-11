from collections import Counter


def report_recipe(step, stage, result):
    icon = "✔" if result.success else "✘"

    print(f"  {icon} {stage}: {step.name}")

    if result.output:
        for line in result.output.splitlines():
            print(f"    {line}")

    return result.success


def report_scan(results: dict[str, str]):
    styles = {
        "available": ("\033[96m", "✔", "Available"),
        "authorized": ("\033[92m", "✔", "Authorized"),
        "denied": ("\033[91m", "✘", "Denied"),
        "unknown": ("\033[93m", "⊘", "Untrusted host"),
        "error": ("\033[90m", "⊘", "SSH error"),
    }

    reset = "\033[0m"
    width = max(map(len, results), default=20)
    separator = "-" * (width + 16)

    print("\nSSH Scan Report")
    print(separator)

    for host, status in results.items():
        color, icon, label = styles[status]

        print(f"{color}{icon}{reset} " f"{host:<{width}}  " f"{color}{label}{reset}")

    print(separator)

    if not results:
        print("No SSH servers found")
        return

    counts = Counter(results.values())
    summary = [f"Found: {len(results)}"]

    for status, (_, _, label) in styles.items():
        if counts[status]:
            summary.append(f"{label}: {counts[status]}")

    print(" | ".join(summary))
