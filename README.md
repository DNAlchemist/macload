# macload

A terminal monitor for macOS. Track CPU and GPU load, memory pressure, swap
traffic and free disk space alongside the processes using the most CPU or memory.

## Run

Requires Python 3.9 or later with the standard library. No third-party packages
or elevated privileges are needed.

```sh
./macload
```

To install the command for your user, put the executable in a directory on your
`PATH`. For example, if you use `~/.local/bin`, run

```sh
mkdir -p ~/.local/bin
ln -s "$PWD/macload" ~/.local/bin/macload
```

## Usage

```sh
macload                        # Refresh every two seconds
macload -s mem -n 8 -i 1       # Show the eight largest processes every second
macload --once                 # Print one snapshot
macload --help
```

Press `c` to sort by CPU, `m` to sort by memory, `Space` to pause or resume
and `q` to quit. Redirecting output automatically selects snapshot mode.
Set `NO_COLOR=1` to disable color.

## Reading the numbers

- **CPU** shows total utilization across all cores. In the process table,
  100% means one fully occupied core. A multithreaded process can exceed 100%.
- **GPU** uses Apple silicon counters when available. Missing counters show
  up as `n/a`.
- **RAM** estimates memory in use excluding file cache. Process memory is
  the physical footprint. For restricted processes, `~` marks resident size
  (RSS) and CPU comes from the rolling average reported by `ps`.
- **Swap** shows space in use and the rate of pages moving in and out.
- **Disk** reports the macOS Data volume. Disk sizes use decimal GB.
  Memory and swap use binary units.

For supported runtimes, the command column can include script and project names.
Review those names before sharing a snapshot.

## Tests

```sh
python3 -m unittest discover -s tests
```
