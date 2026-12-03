# HKGAI research assessment: dynamic attribution

Independent research-track solution. Python 3.11+, no runtime dependencies, UI, wallet or paid API. The starter interface and synthetic fixture are preserved. This is separate from the Mindverse engineering assessment.

## Run

From the repository root:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python demo.py
```

Without installing dependencies, run `python3 -m unittest discover -s tests -v`; the same tests are discoverable by pytest.

`reconstruct(events, version_id)` returns surviving units with `value` and last-set `actor`. `attribute` returns normalized surviving-unit shares. All graph errors raise `ValueError`. See [REPORT.md](REPORT.md) for merge semantics, limitations, proposed validation and the NFT/smart-contract design branches. `demo_output.jsonl` records the fixture demonstration; `VALIDATION.txt` records actual local checks.

## Submission

Submit a separate repository, exact commit SHA, the ZIP produced from that same commit, and REPORT.md. Do not push to the question repository. `git archive --format=zip --prefix=hkgai-research-solution/ HEAD -o ../hkgai-research-source.zip` creates the matching source archive. The SHA and archive checksum are provided separately so the archive need not contain its own hash.

## AI use and effort

AI assistance (ChatGPT/Codex) was used to interpret the task, implement replay and tests, draft the report and run automated checks. The automated checks are documented in VALIDATION.txt. No human review by the candidate is claimed. Before submission, the candidate should personally rerun the commands, inspect merge/tombstone semantics and explain the score limitations and design choices. The candidate should replace this paragraph with an accurate account of what they personally checked and add their actual approximate effort; the suggested 4–6 hours is not a claim of time spent.
