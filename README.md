# Sufii Dev Tools

Three small, dependency-free Python command-line tools that do everyday jobs:

| Tool | What it does |
|---|---|
| `sufii-files` | Organize a messy folder into type folders (Images, Videos, Documents...) and find exact duplicate files |
| `sufii-links` | Check if websites/links are up, with status code and response time |
| `sufii-data` | Convert CSV <-> JSON and clean the data (trim, drop empty/duplicate rows, snake_case headers) |

## Install

```bash
pip install sufii-dev-tools
```

Or run from source:

```bash
git clone https://github.com/sufii112233sufii/sufii-dev-tools
cd sufii-dev-tools
PYTHONPATH=src python3 -m sufii_dev_tools.files --help
```

## Usage

Organize a folder (dry-run first, nothing moves until `--apply`):

```bash
sufii-files organize ~/Downloads
sufii-files organize ~/Downloads --apply
sufii-files duplicates ~/Pictures
```

Check links:

```bash
sufii-links example.com https://github.com
sufii-links --file links.txt
```

Convert and clean data:

```bash
sufii-data people.csv --to json --output people.json
sufii-data people.json --to csv
cat data.csv | sufii-data --to json
```

## Safety

- `organize` is a dry-run by default and never overwrites: name clashes get ` (1)` added.
- `duplicates` only reports; it never deletes anything.
- No tool sends your files anywhere. `sufii-links` only requests the URLs you give it.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## License

MIT - see [LICENSE](LICENSE).
