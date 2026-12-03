from ..scanner import scan


def register(subparser):
    parser = subparser.add_parser("scan", help="Discover SSH hosts in local network")
    parser.add_argument("--subnet", help="Specify IPv4 subnet")
    parser.set_defaults(handler=handle)


def handle(args):
    return scan(args.subnet)
