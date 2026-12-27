# Visual Proof Guide (`fd-ship`)

Capture clear, thorough visual proof on the **final committed tree** before
pushing or opening the PR so reviewers and users can see the finished behavior
directly.

## 1. When Visual Proof Applies

- **Applicable**: UI/frontend edits, full-stack features with user-facing
  surfaces, layout or responsive changes, interactive state flows,
  animations/transitions, or visual CLI/TUI output.
- **Not applicable**: Pure backend APIs, database-only changes, internal
  refactors, libraries, or non-visual CLI logic. Record
  `Visual Proof: N/A (<reason>)` in the PR and Final Report instead of
  generating meaningless captures.

## 2. Choose Screenshots vs. Video Recording

- **Screenshots**: Best for static/stateful UI, layout or styling changes,
  before/after visual comparisons, form validation, and error/empty states.
- **Short video / screen recording**: Best for multi-step interactive flows,
  drag-and-drop, transitions/animations, optimistic updates, or end-to-end
  journeys that static frames cannot prove.
- Combine both when helpful (for example, a short flow recording plus crisp
  before/after comparison screenshots).

### Thoroughness Bar
Cover every applicable state touched by the feature:
- Primary happy path end to end.
- Key non-happy states touched by the change (empty, loading, validation error,
  server error).
- Desktop and narrow/mobile viewports when layout or responsive styling changed.
- Confirm zero unexpected browser console or network errors during capture.

## 3. Before & After Comparisons (When Relevant or Beneficial)

Capture a **Before** baseline when modifying existing UI, redesigning layouts,
or fixing a visual defect. Skip "Before" for net-new pages or components that
had no prior UI.

- **Reuse if already captured**: If a valid "Before" screenshot already exists
  (for example, from an issue, design doc, or earlier investigation), reuse it.
- **Safe temporary worktree (never mutate the main working tree)**: Never run
  `git checkout` in the main working tree (which risks disturbing Pre-Flight
  off-limits files, uncommitted state, or running servers). Instead, capture
  "Before" from `<feature-start-sha>` (or `<base>` when standalone) inside a
  disposable worktree outside the repo:
  1. `git worktree add --detach <temp-dir> <feature-start-sha>`
  2. Capture matching "Before" screenshot(s) at the same viewport and state.
  3. Remove only the disposable temp worktree immediately afterward
     (`git worktree remove --force <temp-dir>`, since dev servers may leave
     untracked build caches inside `<temp-dir>`).
- **Pre-Flight off-limits dirty files during "After" capture**: If off-limits
  dirty files remain in the main working tree and could affect rendered output,
  either capture "After" from a clean detached worktree at `HEAD` or note the
  dirty-tree caveat explicitly in the report.
- **Honest fallback**: If a temporary worktree is impractical (for example, an
  irreversible local DB migration already ran, or dependency/build setup in a
  second tree is prohibitive), do **not** touch the main working tree — capture
  thorough "After" proof and explicitly note
  `Before baseline: Unverified (<reason>)`.

## 4. Tooling Fallback Hierarchy

- **Video recording unavailable**: Capture an ordered step-by-step screenshot
  sequence covering each interaction state.
- **Browser or capture tooling unavailable**: Do not fabricate or silently skip
  visual proof — report `Visual Proof: Unverified (<exact tooling blocker>)`.

## 5. Storage, Git Hygiene & Presentation

- **Store strictly outside the git tree**: Save all screenshots and recordings
  in the harness's artifact directory (where media renders inline for the user)
  or a temp directory outside the repository (e.g., `/tmp/<feature>-proof/`).
  Never save or commit visual proof binaries into the repository unless the
  repo explicitly tracks visual snapshots or docs assets.
- **Label every capture clearly**: Use descriptive names and captions (e.g.,
  `Before — Desktop`, `After — Desktop`, `After — Validation Error`,
  `Walkthrough — Create Flow`).
- **PR body vs. Final Report**:
  - In the **Final Report** to the user: present/embed the screenshots or video
    directly and list their exact artifact paths for easy review or drag-and-drop
    into GitHub.
  - In the **GitHub PR body**: summarize what was visually captured and proven.
    Only embed image/video links that resolve to hosted/uploaded URLs — **never**
    leave broken local filesystem paths (`/tmp/...` or `file://...`) in PR
    markdown.

## 6. Defect Handling & Teardown

- Tear down any dev server, browser session, or temporary worktree you started
  without disturbing pre-existing user processes or files.
- **Stop on visual defects**: If capturing visual proof reveals a real visual
  bug, broken layout, or console/runtime error, **do not push or open the PR**.
  Stop and report the defect so it can be fixed, re-verified, and re-captured
  cleanly.
