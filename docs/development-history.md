# Development history

The harness in this repository was developed in a private repository. Its first commit is dated
2026-07-12, and this release was prepared from commit `3610f4c`, dated 2026-12-17. One more commit
followed it, to record the counts below, the release date in `CHANGELOG.md` and the hosted course
sites in `README.md`. Its files are this repository's first commit.

## What is kept privately

The decision log, the dated status notes and the per-mission records are kept, with the full commit
history, in the author's private development repository. They were removed from this tree when it was
prepared for release. The model documents under `docs/` and the records under `decisions/` remain here;
they carry the dated design and the owner decisions the harness depends on.

## Commits

At commit `3610f4c` the private repository held 476 commits. By the commit author field, 140 were
authored by Claude Code (Anthropic's coding assistant, recorded as `Claude Code (Opus 5.5)`) and 336 by
the author. Those two counts read the author field. The commit messages record more: 323 of the 336
commits under the author's name also carry a `Co-Authored-By` trailer naming a Claude model, so 463 of
the 476 commits record Claude as author or co-author, and 13 do not.

The counts come from these commands, run in the private repository:

- `git rev-list --count 3610f4c`
- `git log --format=%an 3610f4c | sort | uniq -c`
- `git log --format="%an%x09%(trailers:key=Co-Authored-By,valueonly,separator=%x2C)" 3610f4c | grep Claude | cut -f1 | sort | uniq -c`,
  which counts, by author, the commits whose author or `Co-Authored-By` trailer names Claude (140 and 323).
