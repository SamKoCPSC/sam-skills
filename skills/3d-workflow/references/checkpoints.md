# 3D Workflow Checkpoints

Each stage skill owns its own output format. This file defines **only** the
orchestration exit gates, Checkpoint 1 concept-iteration rules, Smart
Checkpoint 2 trigger criteria, Checkpoint 2b revision delta, and Checkpoint 3
assembly order.

---

## Checkpoint 1 — Iterative Concept & Asset Contract Gate (After Phase 1)

### Exit Gate (Verify Before Presenting)
- [ ] Zero `.blend`, `bpy`, or application code files modified.
- [ ] Net-new requests present 2–3 genuinely distinct visual concept directions
      (saved outside git; fallback sketch clearly labeled if image generation is
      unavailable). Reference-supplied requests cite the user's reference image.
- [ ] Asset Contract defines dimensions (meters), orientation/pivot, named
      interactive nodes/animation clips, target runtime(s), lighting/style mood,
      and concrete budgets (triangles, draw calls, max texture size / GPU VRAM,
      GLB byte size, supported compression decoders).
- [ ] If Pre-Flight recorded off-limits dirty git paths, checked planned script
      and app file paths for overlap.

### Iterative Approval Loop
1. Present the **3d-concept** Concept Sheet & Asset Contract verbatim (embedding
   or attaching the generated concept images with clear option labels).
2. Stop and ask:
   > Pick a direction, ask for targeted revisions (silhouette, proportions,
   > materials, palette, lighting, or a turnaround view), or reply to approve
   > this concept and Asset Contract before I start **Phase 2: 30% Blockout**.
3. On revision feedback: refine the selected concept via image-conditioned edits
   (or generate a multi-angle turnaround sheet if requested) and repeat this
   gate until the user explicitly approves. Lock the final approved concept
   image path(s) in the checklist for **3d-blender** and **3d-review**.

---

## Smart Checkpoint 2 — 30% Blockout Gate (After Phase 2)

### Exit Gate (Verify Before Advancing or Pausing)
- [ ] Reproducible `bpy` blockout script runs headless (`--python-exit-code 1`).
- [ ] `blender_audit.py --gate 30` passes (objects exist, bounds within meter
      tolerance, applied scale, named hierarchy and pivots).
- [ ] Multi-view clay/silhouette renders generated outside git and visually
      checked against the approved Phase 1 concept.

### Smart Trigger Rule
- **Pause at Checkpoint 2** when **any** of the following holds:
  - The user requested a blockout review or the asset is a complex hero model /
    multi-object interactive scene.
  - 3D proportions, silhouette, or camera framing noticeably differ from the 2D
    approved concept and need human sign-off before investing in detail/UVs.
  - Scale, pivot placement, or interactive clearances expose an ambiguity in the
    Asset Contract.
- **Otherwise (simple prop matching the concept cleanly at 30%)**: Do **not**
  pause — proceed to Phase 3 (`3d-blender` 60%) and note the passed 30% gate in
  the final summary.

### When Pausing
Show the 30% `blender_audit.py` summary, clay multi-view renders next to the
approved concept, and ask:
> Reply to approve the 30% blockout silhouette and proportions before I proceed
> to **Phase 3: Modeling, UVs, PBR Materials & Animation**.

---

## Checkpoint 2b — Concept or Asset Contract Revision Delta (Mid-Build)

Trigger when geometry complexity, glTF shader limits, or real-time performance
budgets conflict with the approved Phase 1 concept or Asset Contract (see
**engineering-principles** skill #9).

### Exit Gate (Verify Before Presenting)
- [ ] Modeling/integration paused; no hacky workarounds applied (such as hiding
      inverted normals with `DoubleSide` or blowing past VRAM/triangle budgets).
- [ ] Concrete audit metrics or visual evidence cited.
- [ ] Disposition declared for existing artifacts (`keep`, `update`, or
      `regenerate`).

### Presentation Format

```markdown
## Checkpoint 2b: Concept / Asset Contract Revision

**Why Revision Is Needed**
- <concrete geometric, shader, or runtime budget conflict with measured evidence>

**Contract / Visual Delta** (changed items only)
- <updated budget, silhouette simplification, baked-material tradeoff, or decoder change>

**Impact on Existing Artifacts**
- `<script / .blend / .glb / scene file>` — `keep` | `update` | `regenerate` (<one-line reason>)

-> Reply to approve this revision before I resume the 3D build.
```

---

## Checkpoint 3 — Ready to Ship Gate (After Phase 5: Verify & Review)

### Exit Gate (Verify Before Presenting)
- [ ] 90% `blender_audit.py` and exported `glb_audit.py` checks executed via
      **3d-verify** (fresh verifier subagent when supported) with zero
      unresolved `Failed` checks (including `Failed (Flaky)`).
- [ ] Multi-view Blender renders and (for web apps) live browser verification
      proof captured against the final post-fix build outside git.
- [ ] Separate fresh **3d-review** subagent compared the approved Phase 1
      concept against the final renders/live screenshots and audited geometry,
      rendering efficiency, and integration code; all `Must Fix` findings fixed,
      re-verified, and covered by a scoped re-review.
- [ ] If the optional PR Review Loop is active per
      [pr-review-loop.md](./pr-review-loop.md): every PR thread and review-body
      finding has a builder reply, every `Must Fix` thread/item is resolved or
      confirmed resolved by **3d-review**, and the latest **3d-verify** PR
      comment reflects the final pushed `HEAD`.
- [ ] All Pre-Flight off-limits git files remain untouched and no temporary render
      PNGs or scratch files live inside the git working tree.

### Assembly
Present the following blocks in order (and post the signed Checkpoint 3 summary
comment on the PR when the PR Review Loop is active, linking the PR alongside
visual proof in chat), then stop and ask for approval before Phase 6 (Ship /
Handoff):
1. **Asset & Integration Summary**: concise bullets, delivered asset/script
   paths, final measured metrics vs. Asset Contract budgets (triangles, draw
   calls, GPU VRAM, GLB size), PR link if open, and any `Unverified`
   native-target items.
2. **Concept vs. Final Proof**: present/embed the approved Phase 1 concept
   image(s) alongside the final multi-view Blender renders and live web/app
   screenshots (or video) with clear labels and artifact paths.
3. **3d-verify** 3D Verification Ledger.
4. **3d-review** 3D Review Report (including scoped re-review result if
   `Must Fix` edits were made).

> Reply (in chat or on the PR) to approve **Phase 6: Ship / Handoff**, or
> request visual, modeling, or integration changes first.
