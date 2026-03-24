"""Entry point for the context-aware support chatbot.

Usage
-----
Run the interactive demo:
    python main.py

Run the sample dialogs:
    python main.py --scenarios

Run the test suite:
    python main.py --test
"""

from __future__ import annotations

import sys


def main() -> None:
    args = sys.argv[1:]

    if "--test" in args:
        import pytest
        sys.exit(pytest.main(["tests/", "-v"]))

    if "--scenarios" in args:
        from demo.sample_dialogs import run_all_scenarios
        run_all_scenarios()
        return

    # Default: interactive demo
    from demo.interactive_demo import run_interactive_demo
    run_interactive_demo()


if __name__ == "__main__":
    main()
