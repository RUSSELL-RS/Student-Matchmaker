"""Entry point for the Student-Matchmaker application."""

import json
from argparse import ArgumentParser

from studentmatchmaker.presentation_layer.user_interface import UserInterface


def main():
    """Entry point."""
    args = configure_and_parse_commandline_arguments()

    config = None
    if args.configfile:
        with open(args.configfile, 'r') as f:
            config = json.loads(f.read())

    ui = UserInterface(config)
    ui.start()


def configure_and_parse_commandline_arguments():
    """Configure and parse command-line arguments."""
    parser = ArgumentParser(
        prog='main.py',
        description='Start the Student-Matchmaker application with a configuration file.',
        epilog='POC: russell | russellakram77@gmail.com')

    parser.add_argument('-c', '--configfile',
                        help="Configuration file to load.",
                        required=True)
    args = parser.parse_args()
    return args


if __name__ == "__main__":
    main()
