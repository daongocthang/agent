def report_recipe(step, stage, result):
    icon = "✔" if result.success else "✘"

    print(f"  {icon} {stage}: {step.name}")

    if result.output:
        for line in result.output.splitlines():
            print(f"    {line}")

    return result.success


def report_scan(results: list[tuple[str, str]]):
    styles = {
        "available": ("\033[96m", "✔", "Available"),
        "authorized": ("\033[92m", "✔", "Authorized"),
        "denied": ("\033[91m", "✘", "Denied"),
        "unknown": ("\033[93m", "⊘", "Untrusted host"),
        "error": ("\033[90m", "⊘", "SSH error"),
    }

    reset = "\033[0m"
    width = max((len(host) for host, _ in results), default=20)
    separator = "-" * (width + 24)

    print("\nSSH Scan Report")
    print(separator)

    for host, status in results:
        color, icon, label = styles[status]

        print(f"{color}{icon}{reset} " f"{host:<{width}}  " f"{color}{label}{reset}")

    print(separator)

    if not results:
        print("No SSH servers found")
        return

    summary = [f"Found: {len(results)}"]

    for status, (_, _, label) in styles.items():
        count = sum(s == status for _, s in results)

        if count:
            summary.append(f"{label}: {count}")

    print(" | ".join(summary))
