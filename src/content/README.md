# Study content

One JSON file per topic: `NN-subject/<seq>-<slug>.json`. `build.py` loads them with `src/content.py`,
checks them (`content.gate`) and writes the `NOTES` / `SUM` / `MN` block at `/*DATA*/`.

The full format (topic keys, cards, MCQs, `ref`, the lint rules, `errata.json`, and what resets progress)
is in **[`docs-dev/CONTENT_SCHEMA.md`](../../docs-dev/CONTENT_SCHEMA.md)**. How to write questions:
[`docs-dev/QUESTION_WRITING_GUIDE.md`](../../docs-dev/QUESTION_WRITING_GUIDE.md).

Quick reference:
- card `{q, a, m?, ref}`; MCQ `{q, o: [4 options], a: index, why, ref}`; `ref = {sec, rule?, p?}`
- never rename a `topic`, reword a `q` or reorder `sections` without warning Harry (progress resets)
- lint: `cd src && python3 ../tests/t_content.py` (`--all` lists warnings too)
- `lint_baseline.json` (old accepted errors) is empty and should stay that way; `--rebaseline` only after fixing old debt
