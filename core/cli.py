import argparse

from .commands import recipe, guide, scan


def build_parser():
    parser = argparse.ArgumentParser(
        prog="agent",
        description="Recipe-based Linux automation.",
    )

    subparsers = parser.add_subparsers(dest="command")
    for module in (recipe, guide, scan):
        module.register(subparsers)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        return args.handler(args)
    except (FileNotFoundError, ValueError) as e:
        parser.error(str(e))
