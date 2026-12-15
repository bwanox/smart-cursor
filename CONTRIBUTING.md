# Contributing

This repository is being prepared for a possible release; no project license has been selected. Do not assume permission to redistribute or accept outside contributions until the rights holder establishes terms.

## Development checks

Use an isolated virtual environment and run from the repository root:

```sh
python -m venv .venv
. .venv/bin/activate
python -m unittest discover -s tests -v
python main.py --help
```

The suite is intentionally hardware-free. Add regression tests before changing behavior; stub GUI, camera, microphone and network boundaries. Hardware tests must be explicitly consented to and documented separately, including OS, device, permissions and dependencies. Do not run the historical top-level test scripts automatically: some are interactive or use devices/models.

Keep changes focused, explain reproduction and verification, and document compatibility limitations. Never include recordings, transcripts, screenshots, credentials, local model caches or personal paths in a contribution. Review both the working tree and history before any publication. Do not attach sensitive security reports to public issues; the maintainer must establish a private reporting channel before accepting external reports.
