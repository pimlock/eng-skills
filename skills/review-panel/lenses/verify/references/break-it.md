# Break attempts

Pick the attempts that match the change. Each one states the expected safe behavior first, then what you observed.

## Inputs

- Empty, very long (over 64 KiB), Unicode, and shell-metacharacter values for every new flag, field, and name.
- `0`, negative, and maximum values for numeric settings. Check that invalid values fail loudly and do not become defaults (R8).
- Unknown enum strings and misspelled config keys.
- Paths with `..`, absolute paths, symlinks, and trailing slashes for file arguments.

## Lifecycle

- Run the operation twice. Check idempotency or a clear "already exists" error.
- Interrupt it with Ctrl-C or `kill -INT` partway, then check for leftover state with a second read.
- Restart the gateway mid-operation (`review_env.py restart`) and check recovery.
- Stop the sandbox container with `docker stop` on the container from `review_env.py status`, then check what the CLI reports.
- Delete a resource while another command uses it.

## Concurrency

- Run the same mutation from two shells at once (`&` and `wait`). Check the final state and both exit codes.
- Create several sandboxes in parallel when the change touches creation or scheduling.

## Startup and state (R5, R6)

- Restart the gateway with existing sandboxes and rows. Check that every sandbox reappears with the right phase.
- For persisted-state changes, run the base revision's gateway first to create state, then start the head gateway on the same state directory. This is the expensive tier: build the base in a second worktree.

## Failure surfaces

- Point the CLI at a stopped gateway and read the error message.
- Remove a required image or provider and read the error message.
- Check that every failure exits non-zero and that the message tells the user what to do next.
