# Simple benchmarks

Measure only what the change could plausibly affect. A benchmark answers "did this get noticeably slower or bigger?", not "how fast is it?". Report the median of at least 5 runs, and report base and head side by side when the base is cheap to build.

## Base comparison

To build the base CLI without disturbing the worktree:

```shell
git -C <worktree> worktree add --detach <worktree>-base <base-sha>
cd <worktree>-base && mise trust && mise exec -- cargo build -p openshell-cli --bin openshell
```

This doubles the build cost. Do it only when the change touches a hot path or claims a performance effect. Remove the base worktree afterward with `git worktree remove`.

## Recipes

CLI latency, for command-path changes:

```shell
hyperfine --warmup 2 --runs 10 'openshell sandbox list' '<base-cli> --gateway <name> sandbox list'
```

Without `hyperfine`, loop over `/usr/bin/time -p` and take the median.

Time from sandbox creation to the first command, for creation, driver, or supervisor changes. `create` with a command waits for Ready, runs the command, and keeps the sandbox:

```shell
for i in 1 2 3 4 5; do /usr/bin/time -p openshell sandbox create --name bench-$i -- true; done 2>&1 | grep real
```

Delete the `bench-*` sandboxes afterward.

Exec round trip, for relay, SSH, or exec changes:

```shell
hyperfine --runs 20 'openshell sandbox exec review-demo --no-tty -- true'
```

Throughput, for file transfer or streaming changes: upload and download a 100 MiB synthetic file (`head -c 104857600 /dev/urandom`) 3 times and report MiB/s.

Gateway resident memory, for caching, fan-out, or session changes: read RSS with `ps -o rss= -p <gateway-pid>` at idle, then after 10 sandboxes, then after deleting them. Memory that keeps growing after deletion is a finding.

## Reporting

Report the absolute numbers, the delta, and the number of runs. Treat a delta under 10% on a laptop as noise unless it repeats. A slowdown becomes a finding only with a user-visible effect, such as a slower sandbox start, higher memory per sandbox, or lower transfer speed.
