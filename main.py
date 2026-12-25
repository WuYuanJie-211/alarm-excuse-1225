#!/usr/bin/env python3
"""Write the alarm-clock excuse entry to the scorer output directory.

The program is deliberately tiny and dependency-free: it resolves the
destination from the OUTPUT_DIR environment variable (falling back to
/output), makes sure that directory exists, and stores the single entry
line, followed by one trailing newline, as entry.txt with mode 0644.
Nothing is ever written inside the repository itself, so the entry also
works when the checkout is mounted read-only.
"""

import os
import sys
import tempfile

ENTRY_LINE = (
    'I rang at 6:00, you whispered "five more minutes" '
    "in your sleep, and I'm a clock, not a cop."
)
ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"
FILE_MODE = 0o644


def resolve_output_dir(environ=None):
    """Return the configured output directory, ignoring blank values."""
    environ = os.environ if environ is None else environ
    configured = environ.get("OUTPUT_DIR", "").strip()
    return configured or DEFAULT_OUTPUT_DIR


def render_entry():
    """Return the exact bytes that belong in the entry file."""
    return (ENTRY_LINE + "\n").encode("utf-8")


def write_entry(output_dir):
    """Atomically place entry.txt inside output_dir and return its path."""
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, ENTRY_FILENAME)
    payload = render_entry()

    fd, temporary_path = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary_path, FILE_MODE)
        os.replace(temporary_path, destination)
    except BaseException:
        try:
            os.unlink(temporary_path)
        except OSError:
            pass
        raise

    # os.replace preserves the temporary file's mode; set it once more so
    # the result is 0644 regardless of the caller's umask.
    os.chmod(destination, FILE_MODE)
    return destination


def main(argv=None):
    """Entry point: write the line and report success with exit code 0."""
    del argv  # The entry takes no command-line arguments.
    write_entry(resolve_output_dir())
    return 0


if __name__ == "__main__":
    sys.exit(main())
