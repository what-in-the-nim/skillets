# Export operations

Run `python smoke.py` after checkout.

Set `EXPORT_PACKED=1` in worker environments for packed output. For a one-off packed export, run `python export.py --packed 3 5`.

Compare the byte counts of the same sample across checkouts with `python benchmark.py /path/to/baseline`. The baseline checkout contains its own `export.py`. The report gives one size per checkout.

Run `python ready.py results.json` with a JSON mapping from CI job name to status. Each required job must report `success`.
