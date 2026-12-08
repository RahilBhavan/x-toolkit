# Automatic checks and their limits

`scripts/hooks/x_post_guard.py` is wired into Claude's PostToolUse for Write/Edit/MultiEdit/NotebookEdit/Bash. Explicit file writes check the containing managed post; Bash checks managed directories because its output paths are not reliable tool metadata. The hook exits 2 on invalid packets/review-stage holds and reports the reason. This is post-write feedback, not an atomic write blocker. It does not revert content or manufacture receipts. Codex uses the CLI explicitly and the shared pre-commit hook; no unsupported Codex edit hook is claimed.

New managed output lives at `exports/x-posts/<id>/`. Each nonempty directory requires `post-review.json`. Start with `new_post.py` to avoid partial output without a manifest. Draft packets may be incomplete and say so. Review-stage packets fail closed on missing/stale/failed checks, missing/self/rejected reviews or changed artifact/evidence bytes.

The shared `.githooks/pre-commit` retains its file-size guard and runs this guard on staged managed directories. It builds a disk scratch mirror from the **index**, including checker dependencies, identity and all indexed files in the affected packet, then deletes it. A fixed working file cannot mask broken staged bytes. Both endpoints of a rename are checked (the path scan disables rename detection). Full packet deletion is allowed. Files under ignored exports are normally not committed and remain checked through the edit hook/explicit CLI. Do not force-add private exports to exercise a hook; use synthetic isolated fixtures.

This scope is deliberate: it does not intercept every PNG/JSON anywhere, scan unrelated repositories, approve existing connector packages or change external-action gates. Older weekly/proposal workflows must follow the shared skill when revising drafts, then retain their own exact package audits. Absence of a hook finding outside managed scope is no proof. Existing design hooks and their identity-specific checks remain active.

Test with:

```bash
python -m unittest discover -s .agents/skills/x-post-production/tests -v
```

The tests invoke actual checker/hook processes against synthetic packet/Git fixtures, including opposite staged/working content. No network/model/API calls or live publication.
