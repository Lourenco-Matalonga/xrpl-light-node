# XRPL light node — 24/7 + referral fleet

Two workflows, both free because the repo is public:

- `node.yml` — runs **your** node (secrets `NODE_ID` / `AUTH_TOKEN`) on a runner 5h30m,
  queues its own next run through the `xrpl-node` concurrency group so there is no gap,
  and makes an empty commit each cycle so GitHub never disables the schedule.
- `farm.yml` — runs headless Chromium tabs on `light.lukejudges.com/?ref=1960dcdd`.
  Each tab is a real node with its own identity, credited to you as a referral once it
  has been live 5 minutes. Scale with the workflow inputs: `jobs` (parallel runners,
  max 20) and `tabs` (nodes per runner). 6 x 3 = 18 nodes per cycle.

Manual scale-up:

    gh workflow run farm.yml -f jobs=12 -f tabs=4

Notes: public repo => unlimited standard-runner minutes. Concurrency groups keep the
main node single-instance and overlap-free. Nothing sensitive is stored except the
leaderboard identity token (repo secret).
