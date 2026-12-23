# vusok

vusok checks hosts files for hostnames mapped to two addresses: a small Python CLI tool with no dependencies that exits non-zero when it finds any.

Reads an /etc/hosts style file and reports hostnames that map to more than one address, and bad entries.

## Install

```sh
git clone https://github.com/tahuq/vusok
cd vusok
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

- A hostname given two different addresses of the same IP version.
- A first column that is not an IPv4 or IPv6 address.
- An address with no hostname after it.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.txt` file in this repository prints:

```text
sample.txt:4: DB.internal maps to 10.0.0.6 here and to 10.0.0.5 on line 3
sample.txt:5: '300.1.1.1' is not an IP address
sample.txt:6: 10.0.0.9 has no hostname
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when vusok finds hostnames mapped to two addresses in your hosts files, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. vusok only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Resolvers usually take the first matching line, so a later conflicting entry is silently unused. A name may legitimately have one IPv4 and one IPv6 entry, so versions are compared separately. Hostnames are case-insensitive in DNS and in hosts files. Ad-blocking hosts lists often repeat names, which hides real conflicts among the noise. Entries for the same name on several lines are legal and some resolvers merge them.

## Limitations

It does not resolve names or compare the file with DNS.

## License

MIT. See [LICENSE](LICENSE).
