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
## AI use and effort

I used ChatGPT/Codex to help interpret the requirements, implement DAG reconstruction and surviving-unit attribution, develop automated tests, and draft the report, including the NFT and smart-contract design branches.

The AI-assisted workflow ran the unittest suite, which passed all 14 test methods. I personally reran the automated tests and checked the demo outputs, including the contribution scores and the preservation of earlier versions after deletion.

Approximate total effort, including implementation, review, testing and documentation: 4 hours.
