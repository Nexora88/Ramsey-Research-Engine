"""CLI entry point for the non-Exoo K43 multi-family campaign."""

import runpy


if __name__ == "__main__":
    runpy.run_module("rre.non_exoo_seeds", run_name="__main__")
