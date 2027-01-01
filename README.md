# Project page redirects

This site preserves browser links to the nanoGPT MacBook benchmark pages after
the project moved to [cenetex/nanogpt-macbook](https://github.com/cenetex/nanogpt-macbook).

`/nanogpt-macbook/` opens the new site. Browser links to deeper paths keep their
path, query, and section anchor. The redirect runs in the browser; API clients
should use the new address directly. Other paths retain the normal Pages response.

GitHub provides the separate HTTP redirect for the old repository and Git URLs.
The old repository name stays reserved for that redirect.

License: MIT-0.

## Publish the ZERO reader

From a clean, current main checkout, run `scripts/propose-zero.sh` with GitHub
CLI authenticated. It opens a reviewable change to `zero-revision.txt` for the
most recent successful Living Library main push. Review the source revision and
the Pages build before merging. No workflow editing is needed for new assets.
Revert the pin to a previous manifest-bearing commit to roll back.

The Pages job checks the pinned source and staged files against the release
manifest, then loads the reader, turns networking off, and tests saved history
and the classic model. To reproduce locally, check out the pinned ZERO revision
as `zero-source` in a fresh Pages checkout. Run `python3 scripts/test_zero.py`,
`python3 scripts/zero.py stage` and `python3 scripts/check_offline.py` with
Playwright and Chrome or Chromium installed.
