# Batch exporter

A scheduled job converts each batch of incoming records to JSON and hands it to the delivery worker. The same renderer can be used locally.

## Quick start

Install Python 3.11. From the project directory run

```sh
python3 -c 'from exporter import render; print(render(["One", "Two"]))'
```

This prints `["One", "Two"]`.

## Installation

Deploy the project directory with the batch runner. The renderer uses the Python standard library. No package installation is needed.

## Configuration

Set environment variables in the worker configuration. Restart the affected worker to apply a change.

### Input batches

| Setting | Default | Purpose |
| --- | --- | --- |
| `EXPORT_LIMIT` | `100` | Maximum records per batch |

### JSON output

| Setting | Default | Purpose |
| --- | --- | --- |
| `EXPORT_ASCII` | `false` | Set to `true` to escape non-ASCII characters |

### Delivery worker

| Setting | Default | Purpose |
| --- | --- | --- |
| `DELIVERY_QUEUE` | `exports` | Destination for completed batches |
| `DELIVERY_RETRIES` | `3` | Attempts before marking delivery failed |

## Operations

### Check a deployment

Run the quick start command in the worker environment. Check the number of records and inspect the output before scheduling the next job.

### Retry a batch

Inspect the destination before resubmitting a batch. Use the batch ID to look up the last successful delivery.

## Troubleshooting

### Unexpected JSON output

Compare the worker's environment with the configuration above. Check that the job has restarted.

### Missing records

Inspect the input size and batch limit first. Records beyond the limit belong in the next batch.

## Development

Run `python3 -m unittest discover` from the repository root.
