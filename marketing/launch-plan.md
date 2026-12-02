# Launch Plan

## Sequence (one week, low-key OSS launch)

1. **Day 0 — repo public.** Tag `v1.1.0`, confirm the release workflow
   attaches all 8 `dist/` files, verify `SHA256SUMS` from the release
   download (not just the local copy). Publish `/skills` pages with the
   release manifest wired in.
2. **Day 1 — GitHub + Discord.** Release notes (see
   `drafts/github-release.md`), Discord announcement. Watch issues for
   install problems; fix docs same-day.
3. **Day 2 — Reddit (one community) + Threads.** Post the tutorial, not
   the pitch: "I made my AI show its budget math" with the worked
   example. Answer every question; edit the post with corrections.
4. **Day 3 — LinkedIn + Facebook.** Practitioner angle: deterministic
   checks behind AI advice. Same worked example, new framing.
5. **Day 5 — Product Hunt.** Only if days 1–4 surfaced no install bugs.
   Maker comment explains the engine; first comment answers "why not
   just ask ChatGPT?" with the non-amortizing example.
6. **Day 7 — video + tutorial.** Publish the 5-minute walkthrough and
   the written tutorial; link both from the skill pages.

## Checklist before day 0

- [ ] `validate.py --run-cli --strict` passes on the tagged tree
- [ ] 144 tests pass on the tagged tree
- [ ] `dist/` rebuilt from the tag; checksums match the release page
- [ ] Manifest published at `/skills/manifest.json`, pages render from it
- [ ] Install guides tested paths re-read (no command invented for launch)
- [ ] SECURITY.md contact path works; issue templates render
- [ ] No real financial data anywhere in the repo (`validate.py` secrets scan)

## Rollback

- Docs bug: fix forward, note it in the release comments.
- Wrong numbers in the engine: yank the release, fix, add a regression
  test, re-tag as `v1.0.1` with a changelog entry. Never silently
  re-upload different bytes under the same tag (checksums would lie).
- Install breakage on one platform: mark that tab "known issue" with a
  workaround within 24h; don't pull the whole launch.

## What success looks like

Return visits to the skill pages, issues that show real usage
("tried X, got Y, expected Z"), and at least one community-contributed
worked example or fix within a month. Download counts are diagnostic
only — downloads are not installs.
