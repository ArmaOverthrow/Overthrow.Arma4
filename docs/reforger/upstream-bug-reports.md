# Upstream Reforger bug reports

Bugs in Arma Reforger itself that Overthrow works around are written up as the RFG series. This page is a pointer plus the working rules; it holds no report text.

- Reports and index: [`docs/bugs/reforger/README.md`](../bugs/reforger/README.md), one file per report (`RFG-NNN.md`). The internal `docs/bugs/BUG-NNN.md` series is separate.
- Tracker: `https://report.bistudio.com/projects/arma-reforger/reforger-modding/ARMD-NN`. Each submitted file carries its URL in `relatedExternal:`. RFG-001..004 map to ARMD-10..13, RFG-006..009 to ARMD-14..17.

## Carried over from session notes (2026-12-29)

Working rules:

- The user submits upstream reports. An agent drafts the `RFG-NNN.md` file and stops there.
- Check the RFG index before drafting, so a finding is not filed twice. A new finding takes the next RFG number.
- When Bohemia answers, update the file's `status:` and re-test whether the Overthrow workaround is still needed. A report closed as fixed is not proof: RFG-004 (ARMD-13) was reported fixed in 1.8 and still measured broken on 1.8.0.10.
- Citations in RFG-001..009 were checked against 1.7.0.54. Re-check line numbers after the reference tree is updated.
- Retest method that worked for the two persistence reports: an Init-tier autotest, not a dedicated server. `tools/run-tests.sh` resets the profile's save state on each launch, which removes the stale-local-data confound, and `PersistenceConfig` exposes `m_bSelfSpawn`, `m_bStorageRoot` and `IsScripted()` to script, so "which config won" is a direct read. Details and the two probe traps are in `RFG-006.md`.

Open obligations (unconfirmed: none of these shows as done in the RFG files as of 2026-12-29):

- ARMD-13 / RFG-004: reply to Bohemia with the 1.8.0.10 measurement (still broken).
- ARMD-14 / RFG-006: withdraw or confirm (not a bug; a mod config wins at `Priority >= 32500`).
- ARMD-15 / RFG-007: clarification reply plus a `-loglevel spam -persistence dig` log from a rebuilt minimal hook. Our failing requests were a collection query with no `Include`; Bohemia's repro used a single-id `Include`.
- RFG-011 (1.8 persistence `Common.conf` / `Mission.conf` broken as inheritance bases): drafted, not submitted.
- The RFG-006 result unblocks a mod-side fix for arsenal boxes (RFG-005 / BUG-116). Config selection is proven; the serializer round trip is not tested.

Idea, not planned work:

- The user wants to ask Bohemia for an API on the feedback tracker, so report status can sync into the RFG frontmatter and stay linked to the internal BUG series. If that API appears it is a dev-ops tooling feature.
