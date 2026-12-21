#!/usr/bin/env bash
# Copies the pipeline and the assets it needs to hpufficio. Run from Git Bash:
#   bash scripts/marketing_autopilot/deploy.sh
# It does not touch crontab and never overwrites the server's state.json.
#
# Then add this line with `crontab -e` on hpufficio (server time zone is Europe/Rome):
#   0 8 * * 1,4 cd /home/tommy/ufficio/automazioni/triptych-marketing && /usr/bin/python3 -m scripts.marketing_autopilot --run >> marketing.log 2>&1
#
# To skip an item already published by hand, create scripts/marketing_autopilot/state.json there:
#   {"produced": {"devlog-02-gtx1650": {"slot": "2026-12-24"}}}
# If Muse answers 403, the portineria requires MUSE_BRIDGE_TOKEN in the cron environment.
# Playwright is not installed on the server, so slides are drawn by the Pillow renderer.
set -euo pipefail
cd "$(dirname "$0")/../.."
DEST=ufficio/automazioni/triptych-marketing
tar -cz --exclude=__pycache__ --exclude=state.json scripts/marketing_autopilot docs/img docs/assets/fonts |
  ssh hpufficio "mkdir -p $DEST && tar -xzf - -C $DEST"
ssh hpufficio "cd $DEST && python3 -m scripts.marketing_autopilot --dry-run"
