# Craft Inventory Backend

Backend API for tracking craft supplies and projects.

Git Workflow Rules
Keep main clean

main should always be in a runnable, known-good state.
No half-done features or broken experiments go directly on main.
Use feature branches for each unit of work

Create a new branch from main for each unit or feature (for example: readme-touchup, unit-1-setup).
Do all related changes for that work on the feature branch.
Merge back into main only when the branch is in a good, working state.
Practice good commit hygiene

Each commit should represent one focused change.
Avoid mixing unrelated changes (for example: code, docs, and config all at once).
Do not commit generated or local-only files (like SQLite .db files).
Write why-based commit messages

Explain why the change was made, not just “what” changed.
Bad examples: update, fix, more changes.
Better examples:
“Add initial README to explain project purpose”
“Set up Flask app factory for API bootstrap”
“Document local dev setup in README”
Merge in a way that keeps history readable

Keep main up to date before merging a feature branch.
Prefer merges that keep the branch history visible (non-fast-forward / merge commits), so it’s clear where feature work happened.
After a feature branch is merged and pushed, delete the branch locally and on the remote to keep the branch list clean.