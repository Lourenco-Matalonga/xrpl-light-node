# XRPL light node (24/7)

Runs [Challenger Light](https://github.com/LJ-XRPL/challenger) on GitHub Actions so the
node stays online without any device of yours being switched on.

Workflow `node.yml`: 5h30m per job, queues the next run before exiting, keeps a rolling
concurrency group so there is no overlap, and makes an empty commit each run so GitHub
does not disable the schedule after 60 idle days.

Identity (node id + auth token) lives in repo secrets `NODE_ID` and `AUTH_TOKEN`.
No wallet keys, no funds, nothing sensitive beyond a leaderboard identity.
