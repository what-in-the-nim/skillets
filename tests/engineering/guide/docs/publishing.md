# Publishing reports

## Prepare the report

Generate the report as `report.csv` in the project directory. Confirm the export has finished before copying it.

## Publish

Run `python3 publish.py report.csv releases`. This creates the directory if needed and replaces an existing report with the same name.

## Check the release

Compare the printed path with the intended destination. Open the published file and check its first and last rows.
