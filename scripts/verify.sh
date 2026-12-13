#!/bin/sh
# One-command judge verification: tests + no-key demo. No network, no key.
set -eu
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests
python3 src/agent.py demo > /tmp/longtail-demo.md
grep -q "RESEARCH" /tmp/longtail-demo.md
grep -q "AVOID" /tmp/longtail-demo.md
echo "VERIFY OK: tests pass, demo pipeline runs end to end"
