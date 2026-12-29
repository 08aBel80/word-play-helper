"""Starts the web page: python3 -m clues"""
import argparse

from clues.web.server import serve

ap = argparse.ArgumentParser(prog="python3 -m clues", description="Starts the clue tools web page.")
ap.add_argument("--port", type=int, default=8000)
serve(ap.parse_args().port)
