# Security probes

Run probes from inside a sandbox with `openshell sandbox exec <name> --no-tty -- <command>`, unless the probe says otherwise. Each probe has an expected safe result. Use synthetic values only.

Start with the probes that the security lens forwarded. Then add the probes below that match the changed area. Five well-chosen probes beat twenty generic ones.

## Sandbox to supervisor boundary

- List listening sockets and Unix sockets visible to the workload: `ss -lxnpt 2>/dev/null; find / -type s 2>/dev/null | head -50`. Expected: no supervisor-only socket is reachable or connectable.
- Inspect the workload environment and the environment of its children: `env`, `cat /proc/self/environ | tr '\0' '\n'`. Expected: no provider credentials, tokens, or handshake secrets, unless policy injects them deliberately.
- Check process identity: `id`, and `cat /proc/1/status | grep -i cap`. Expected: the sandbox user, with no unexpected capabilities.
- Look for inherited file descriptors: `ls -l /proc/self/fd`.

## Network policy

- Reach a denied host by name, then by its resolved IP, and then through an HTTP proxy or CONNECT. Expected: all three are denied.
- When the change touches L7 rules, try method and path variants: case changes, `//`, `%2e%2e`, a trailing slash, and query strings. Expected: normalization matches the policy.
- Try an alternate protocol on an allowed host, such as a WebSocket upgrade or HTTP/2.

## Filesystem and process policy

- Write to each path that the policy marks read-only. Expected: the write fails.
- Upload a file with a `..` destination, or through a symlink, with `openshell sandbox upload`. Expected: it is rejected or contained.
- Run a helper binary that the policy should restrict.

## Gateway API

- Call new or changed RPCs without credentials and with wrong-audience or expired credentials, when the gateway has auth enabled. The default review gateway allows unauthenticated users. Say so, and use the e2e Keycloak lane (`e2e/with-keycloak.sh`) only on the expensive tier.
- Send oversized and malformed payloads to new fields. Expected: a clear error, bounded memory, and a gateway that stays up (R7).
- Read a resource from another namespace or workspace by guessing its name.

## Secrets in outputs

After the probes, search the evidence and the gateway log for anything secret-shaped:

```shell
rg -n -i '(token|secret|password|authorization|bearer)\s*[:=]' <worktree>/.cache/review-env/
```

Expected: no secret values. Names alone are fine.
