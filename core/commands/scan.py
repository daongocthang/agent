import argparse

from ..scanner import scan


def register(subparser):
    parser = subparser.add_parser(
        "scan", help="Discover SSH hosts in local network"
    )  # type: argparse.ArgumentParser

    parser.add_argument(
        "--user",
        nargs="+",
        default=None,
        metavar="USER",
        help="Check SSH authentication for one or more users",
    )
    parser.add_argument("--subnet", help="Specify IPv4 subnet")
    parser.set_defaults(handler=handle)


def handle(args):
    return scan(args.subnet, args.user)
