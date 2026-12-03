from ..guide import show_guide


def register(subparser):
    parser = subparser.add_parser("guide", help="Show usage guide")
    parser.add_argument("topic", nargs="?", help="Guide topic (e.g. remote)")
    parser.set_defaults(handler=handle)


def handle(args):
    show_guide(args.topic)
