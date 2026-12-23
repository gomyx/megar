# megar

megar is a Python tool that checks requirements files for unpinned packages and prints a short report you can diff in CI.

Reports packages in a pip requirements file that are not pinned to one exact version.

## Install

```sh
git clone https://github.com/gomyx/megar
cd megar
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.txt
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.txt", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- A requirement with no version at all.
- A requirement with a range (`>=`, `~=`, `<`) but no exact `==` pin.
- Option lines such as `-r` or `--hash` and direct `name @ url` references are skipped.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.txt` file in this repository prints:

```text
sample.txt:3: flask has a range but no exact pin (use ==)
sample.txt:4: click is not pinned
sample.txt:5: urllib3 has a range but no exact pin (use ==)
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when megar finds unpinned packages in your requirements files, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. megar only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Without exact pins, two installs on different days can resolve different versions. A `>=` range has no upper bound, so a new major release is picked up automatically. Lock tools such as pip-compile write exact pins precisely to avoid this drift. Environment markers after a semicolon do not pin anything; they only select a platform.

## Limitations

It reads one file at a time and does not follow `-r` includes.

## License

MIT. See [LICENSE](LICENSE).
