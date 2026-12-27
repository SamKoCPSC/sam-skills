# Visual Proof Guide (`fd-verify`)

Capture clear, thorough visual proof during verification so the user can
inspect real UI behavior (and before/after comparisons when relevant) **before**
approving ship, and reuse those captures in **fd-ship** without running the
browser twice.

## 1. When Visual Proof Applies

- **Applicable**: UI/frontend edits, full-stack features with user-facing
  surfaces, layout or responsive changes, interactive state flows,
  animations/transitions, or visual CLI/TUI output.
- **Not applicable**: Pure backend APIs, database-only changes, internal
  refactors, libraries, or non-visual CLI logic. Record
  `Visual Proof: N/A (<reason>)` in the Verification Ledger instead of
  generating meaningless captures.

## 2. Choose Screenshots vs. Video Recording

- **Screenshots**: Best for static/stateful UI, layout or styling changes,
  before/after visual comparisons, form validation, and error/empty states.
- **Short video / screen recording**: Best for multi-step interactive flows,
  drag-and-drop, transitions/animations, optimistic updates, or end-to-end
  journeys that static frames cannot prove.
- Combine both when helpful (for example, a short flow recording plus crisp
  before/after comparison screenshots).

### Coverage
Do **not** maintain a separate visual checklist — capture directly during the
same browser pass covering [fullstack-verification.md](./fullstack-verification.md)
§1 (real interaction/happy path, zero console/network errors, touched non-happy
states, and desktop + mobile viewports when layout changed) plus every
`Live-Verified` UI unit.

## 3. Before & After Comparisons (When Relevant or Beneficial)

Capture a **Before** baseline when modifying existing UI, redesigning layouts,
or fixing a visual defect. Skip "Before" for net-new pages or components that
had no prior UI.

- **Default path (pre-edit baseline, before code edits or migrations)**:
  Capture the "Before" screenshots while the main working tree is still
  untouched at `<feature-start-sha>`. This runs directly against the existing
  dev server, `.env`, `node_modules`, and un-migrated local database with zero
  worktree overhead. Record the exact capture context alongside the saved paths
  (URL/route, viewport dimensions, data/auth state, interaction steps) so the
  verifier reproduces matching "After" shots, and stop any dev server or
  browser you started before returning so later verification does not hit port
  clashes. (If pre-existing off-limits dirty files could visibly affect the
  captured screen, note the caveat explicitly.)
- **Reuse if already available**: If a valid "Before" screenshot already exists
  in an issue, PR, or design doc, reuse it.
- **Standalone fallback (only when edits already exist with no prior baseline)**:
  Never run `git checkout` in the main working tree. If a "Before" capture is
  still needed when running **fd-verify** or **fd-ship** standalone, use a
  disposable detached worktree outside the repo:
  1. `git worktree add --detach <temp-dir> <feature-start-sha>` (or `<base>`)
  2. Capture matching "Before" screenshot(s) at the same viewport and state.
  3. Remove only the disposable temp worktree immediately afterward
     (`git worktree remove --force <temp-dir>`, since dev servers may leave
     untracked build caches inside `<temp-dir>`).
  - If a second worktree is impractical (missing `.env`/`node_modules`, port
    clashes, or an already-migrated local DB), do **not** disturb the main
    working tree — capture thorough "After" proof and note
    `Before baseline: Unverified (<reason>)`.

## 4. Stale-Evidence & Tooling Fallbacks

- **Re-capture after fixes**: Whenever a follow-up fix modifies rendered UI,
  re-capture the affected "After" visuals so the final proof matches the final
  code (reusing the original "Before" baseline).
- **Video recording unavailable**: Fall back to an ordered step-by-step
  screenshot sequence covering each interaction state.
- **Browser or capture tooling unavailable**: Do not fabricate or silently skip
  visual proof — report `Visual Proof: Unverified (<exact tooling blocker>)`.

## 5. Storage, Git Hygiene & Presentation

- **Store strictly outside the git tree (in a path readable after exit)**: Save
  all screenshots and recordings in the harness's artifact directory (where
  media renders inline for the user) or a shared temp directory outside the
  repository (e.g., `/tmp/<feature>-proof/`) so captures persist after the
  verifier subagent finishes. Never save or commit visual proof binaries into
  the repository unless the repo explicitly tracks visual snapshots or docs
  assets.
- **Label every capture clearly**: Use descriptive captions (e.g.,
  `Before — Desktop`, `After — Desktop`, `After — Validation Error`,
  `Walkthrough — Create Flow`).
- **Verification Ledger & Final Report vs. GitHub PR body**:
  - In the **fd-verify** Verification Ledger and **fd-ship** Final Report:
    present/embed the captures directly to the user with labels and exact
    artifact paths (for immediate review or drag-and-drop into GitHub).
  - In the **GitHub PR body**: summarize what was visually captured and proven.
    Only embed image/video links that resolve to hosted/uploaded URLs — **never**
    leave broken local filesystem paths (`/tmp/...` or `file://...`) in PR
    markdown.
- **Teardown before returning**: Stop any dev server, browser process, or
  temporary worktree you started before returning the ledger, without
  disturbing pre-existing user state.
