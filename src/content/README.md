# Study content

One JSON file per topic: `NN-subject/<seq>-<slug>.json`. `build.py` loads them with `src/content.py`,
checks them (`content.gate`) and writes the `NOTES` / `SUM` / `MN` block at `/*DATA*/`.

The full format (topic keys, cards, MCQs, `ref`, the lint rules, `errata.json`, and stable ids)
is in **[`docs-dev/CONTENT_SCHEMA.md`](../../docs-dev/CONTENT_SCHEMA.md)**. How to write questions:
[`docs-dev/QUESTION_WRITING_GUIDE.md`](../../docs-dev/QUESTION_WRITING_GUIDE.md).

Quick reference:
- card `{id, q, a, m?, ref}`; MCQ `{id, q, o: [4 options], a: index, why, ref}`; section `[heading, bullets, sid]`; `ref = {sec, rule?, p?}`
- progress is keyed on ids: never edit or reuse an `id`; new items: `python3 content.py --assign-ids`; deleted items: `retired_ids.json`
- lint: `cd src && python3 ../tests/t_content.py` (`--all` lists warnings too)
- `lint_baseline.json` (old accepted errors) is empty and should stay that way; `--rebaseline` only after fixing old debt
