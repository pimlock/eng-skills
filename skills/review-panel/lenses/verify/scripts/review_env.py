#!/usr/bin/env -S uv run --no-project python
import argparse
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

MARKER = "# managed by review-panel review_env.py"
NAMESPACE_LABEL = "openshell.ai/sandbox-namespace"
DEMO_IMAGE = "ghcr.io/nvidia/openshell-community/sandboxes/base:latest"
BASE_POLICY = Path(__file__).resolve().parent.parent / "assets" / "base-policy.yaml"
IMAGE_SOURCE_PREFIXES = (
    "crates/openshell-supervisor",
    "crates/openshell-sandbox",
    "crates/openshell-isolation",
    "crates/openshell-policy",
    "crates/openshell-core",
    "crates/openshell-ocsf",
    "deploy/docker/",
    "proto/",
)


def run(args, cwd, env=None, check=True, timeout=None, capture=True):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=capture, text=True, timeout=timeout)
    if check and result.returncode != 0:
        raise SystemExit(f"{' '.join(args)} failed ({result.returncode}): {(result.stderr or '').strip()[-2000:]}")
    return result


def worktree_root(path):
    return Path(run(["git", "rev-parse", "--show-toplevel"], cwd=path).stdout.strip())


def main_checkout(root):
    common = Path(run(["git", "rev-parse", "--git-common-dir"], cwd=root).stdout.strip())
    if not common.is_absolute():
        common = (root / common).resolve()
    return common.parent


def slug_for(root):
    digest = hashlib.sha1(str(root).encode()).hexdigest()[:6]
    base = "".join(c if c.isalnum() else "-" for c in root.name.lower()).strip("-")[:24]
    return f"{base}-{digest}"


def state_dir(root):
    return root / ".cache" / "review-env"


def load_env(root):
    path = state_dir(root) / "env.json"
    return json.loads(path.read_text()) if path.exists() else None


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def docker_ok():
    return shutil.which("docker") is not None and subprocess.run(["docker", "info"], capture_output=True).returncode == 0


def image_exists(image):
    return subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode == 0


def new_env(root):
    slug = slug_for(root)
    sd = state_dir(root)
    return {
        "worktree": str(root),
        "gateway": f"review-{slug}",
        "namespace": f"review-{slug}",
        "port": free_port(),
        "image_tag": f"review-{slug}",
        "supervisor_image": f"openshell/supervisor:review-{slug}",
        "sandbox_runtime_image": f"openshell/sandbox:review-{slug}",
        "gateway_state_dir": str(sd / "gateway"),
        "log": str(sd / "gateway.log"),
        "evidence_dir": str(sd / "evidence"),
        "sccache_dir": str(main_checkout(root) / ".cache" / "sccache"),
    }


def grpc_endpoint(port):
    # Docker Desktop supervisors cannot reach the host through 127.0.0.1.
    host = "host.docker.internal" if sys.platform == "darwin" else "127.0.0.1"
    return f"http://{host}:{port}"


def gateway_env(env):
    return {
        "OPENSHELL_GATEWAY": env["gateway"],
        "OPENSHELL_DOCKER_GATEWAY_NAME": env["gateway"],
        "OPENSHELL_SERVER_PORT": str(env["port"]),
        "OPENSHELL_GRPC_ENDPOINT": grpc_endpoint(env["port"]),
        "OPENSHELL_SANDBOX_NAMESPACE": env["namespace"],
        "OPENSHELL_DOCKER_GATEWAY_STATE_DIR": env["gateway_state_dir"],
        "OPENSHELL_SUPERVISOR_IMAGE": env["supervisor_image"],
        "OPENSHELL_SANDBOX_RUNTIME_IMAGE": env["sandbox_runtime_image"],
        "SCCACHE_DIR": env["sccache_dir"],
    }


def write_mise_local(root, env):
    path = root / "mise.local.toml"
    if path.exists() and MARKER not in path.read_text():
        raise SystemExit(
            f"{path} exists and is not managed by review_env.py. Merge these [env] values into it by hand:\n"
            + "\n".join(f'{k} = "{v}"' for k, v in gateway_env(env).items())
        )
    lines = [MARKER, "[env]"] + [f'{k} = "{v}"' for k, v in gateway_env(env).items()]
    path.write_text("\n".join(lines) + "\n")


def child_env(root, env):
    merged = dict(os.environ)
    merged.update(gateway_env(env))
    merged["PATH"] = f"{root / 'scripts' / 'bin'}{os.pathsep}{merged.get('PATH', '')}"
    return merged


def cli(root, env, *args, timeout=120):
    return subprocess.run(
        ["mise", "exec", "--", "openshell", "--gateway", env["gateway"], *args],
        cwd=root,
        env=child_env(root, env),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def cmd_plan(root, args):
    env = load_env(root) or new_env(root)
    target = Path(os.environ.get("CARGO_TARGET_DIR", root / "target"))
    gateway_bin = target / "debug" / "openshell-gateway"
    cli_bin = target / "debug" / "openshell"
    sccache = Path(env["sccache_dir"])
    images = {i: image_exists(i) for i in (env["supervisor_image"], env["sandbox_runtime_image"])} if docker_ok() else {}
    warm = gateway_bin.exists() and cli_bin.exists()
    images_ready = all(images.values() or [False])
    if warm and images_ready:
        estimate = "2-5 min (incremental builds only)"
    elif warm:
        estimate = "10-20 min (includes building both images)"
    elif sccache.exists():
        estimate = "15-25 min (gateway, CLI, and both images; shared sccache)"
    else:
        estimate = "30-45 min (cold build of gateway, CLI, and both images)"
    head = run(["git", "rev-parse", "HEAD"], cwd=root).stdout.strip()
    changed = []
    if args.base:
        base = run(["git", "merge-base", args.base, head], cwd=root).stdout.strip()
        changed = run(["git", "diff", "--name-only", base, head], cwd=root).stdout.split()
    image_paths = [p for p in changed if p.startswith(IMAGE_SOURCE_PREFIXES)]
    report = {
        "worktree": str(root),
        "head": head,
        "rebuild_images_recommended": bool(image_paths) if args.base else None,
        "image_affecting_paths": image_paths[:20],
        "docker_reachable": docker_ok(),
        "mise_available": shutil.which("mise") is not None,
        "gateway_binary_built": gateway_bin.exists(),
        "cli_binary_built": cli_bin.exists(),
        "shared_sccache": str(sccache) if sccache.exists() else None,
        "review_images_present": images,
        "existing_env": load_env(root),
        "estimated_setup": estimate,
        "note": "The estimate covers setup through a passing smoke check. The image recommendation is a path heuristic; rebuild when unsure.",
    }
    print(json.dumps(report, indent=2))


def build_images(root, env):
    build_env = child_env(root, env)
    build_env.update({"CONTAINER_ENGINE": "docker", "IMAGE_TAG": env["image_tag"]})
    for target in ("supervisor", "sandbox"):
        print(f"building {target} image with tag {env['image_tag']}...", flush=True)
        run(["mise", "run", f"build:docker:{target}"], cwd=root, env=build_env, capture=False)


def cmd_up(root, args):
    if not docker_ok():
        raise SystemExit("docker daemon is not reachable")
    env = load_env(root)
    if env and env.get("pid") and pid_alive(env["pid"]):
        print(f"already running: gateway {env['gateway']} pid {env['pid']} on port {env['port']}")
        return
    env = env or new_env(root)
    if port_open(env["port"]):
        env["port"] = free_port()
    sd = state_dir(root)
    sd.mkdir(parents=True, exist_ok=True)
    Path(env["evidence_dir"]).mkdir(parents=True, exist_ok=True)
    write_mise_local(root, env)
    subprocess.run(["mise", "trust", "--quiet", str(root / "mise.toml")], cwd=root, capture_output=True)
    subprocess.run(["mise", "trust", "--quiet", str(root / "mise.local.toml")], cwd=root, capture_output=True)

    if args.rebuild_images or not all(image_exists(i) for i in (env["supervisor_image"], env["sandbox_runtime_image"])):
        build_images(root, env)

    print("building the worktree CLI...", flush=True)
    run(["mise", "exec", "--", "openshell", "--version"], cwd=root, env=child_env(root, env), capture=False)

    log = open(env["log"], "ab")
    process = subprocess.Popen(
        ["mise", "run", "gateway:docker"],
        cwd=root,
        env=child_env(root, env),
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    env["pid"] = process.pid
    env["started_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    (sd / "env.json").write_text(json.dumps(env, indent=2) + "\n")

    deadline = time.time() + args.timeout * 60
    while time.time() < deadline:
        if process.poll() is not None:
            raise SystemExit(f"gateway exited with {process.returncode}; see {env['log']}")
        if port_open(env["port"]):
            status = cli(root, env, "status")
            if status.returncode == 0:
                break
        time.sleep(5)
    else:
        raise SystemExit(f"gateway not ready after {args.timeout} min; see {env['log']}")

    smoke_result = smoke(root, env)
    if smoke_result["exit"] != 0:
        raise SystemExit(f"gateway is up but sandbox smoke check failed:\n{smoke_result['output']}\nsee {env['log']}")
    write_usage(root, env)
    print(json.dumps({k: env[k] for k in ("gateway", "port", "namespace", "pid", "log", "evidence_dir")}, indent=2))
    print(f"\nUsage notes: {sd / 'USAGE.md'}")


def smoke(root, env):
    name = f"review-smoke-{os.getpid()}"
    marker = f"REVIEW_SMOKE_OK_{os.getpid()}"
    result = cli(root, env, "sandbox", "create", "--name", name, "--policy", str(BASE_POLICY), "--no-keep", "--", "echo", marker, timeout=600)
    output = (result.stdout + result.stderr).strip()
    ok = result.returncode == 0 and marker in result.stdout
    return {"sandbox": name, "exit": result.returncode if ok or result.returncode else 1, "output": output[-2000:]}


def write_usage(root, env):
    text = f"""# Review environment

Gateway `{env['gateway']}` runs from this worktree on http://127.0.0.1:{env['port']}.
Sandboxes use namespace `{env['namespace']}` and images `{env['supervisor_image']}` and `{env['sandbox_runtime_image']}`.

Inside this worktree, with mise activated in your shell, `openshell` is this checkout's CLI and targets this gateway:

```shell
cd {root}
openshell status
openshell sandbox list
openshell sandbox create --name try-it --from {DEMO_IMAGE} --policy {BASE_POLICY} --detach
openshell sandbox connect try-it
```

`scripts/bin/openshell` rebuilds the CLI when sources change. The gateway does not rebuild itself; restart it after a gateway change:

```shell
uv run --no-project python {Path(__file__).resolve()} restart
```

Logs: `{env['log']}`. Evidence: `{env['evidence_dir']}`.

Tear everything down (sandboxes, gateway, images, registration, mise.local.toml; evidence stays):

```shell
uv run --no-project python {Path(__file__).resolve()} down
```
"""
    (state_dir(root) / "USAGE.md").write_text(text)


def stop_gateway(env):
    pid = env.get("pid")
    if not pid or not pid_alive(pid):
        return False
    try:
        os.killpg(pid, signal.SIGTERM)
    except ProcessLookupError:
        return False
    for _ in range(40):
        if not pid_alive(pid):
            return True
        time.sleep(0.5)
    os.killpg(pid, signal.SIGKILL)
    return True


def cmd_status(root, args):
    env = load_env(root)
    if not env:
        raise SystemExit("no review environment in this worktree")
    alive = bool(env.get("pid")) and pid_alive(env["pid"])
    status = cli(root, env, "status") if alive else None
    smoke_result = smoke(root, env) if alive and args.smoke else None
    containers = run(
        ["docker", "ps", "-a", "--filter", f"label={NAMESPACE_LABEL}={env['namespace']}", "--format", "{{.Names}} {{.Status}}"],
        cwd=root,
        check=False,
    ).stdout.strip()
    print(
        json.dumps(
            {
                "gateway": env["gateway"],
                "pid": env.get("pid"),
                "process_alive": alive,
                "cli_status_exit": status.returncode if status else None,
                "cli_status": (status.stdout.strip() if status else None),
                "containers": containers.splitlines(),
                "smoke": smoke_result,
            },
            indent=2,
        )
    )


def cmd_restart(root, args):
    env = load_env(root)
    if not env:
        raise SystemExit("no review environment in this worktree; run up")
    stop_gateway(env)
    env["pid"] = None
    (state_dir(root) / "env.json").write_text(json.dumps(env, indent=2) + "\n")
    cmd_up(root, args)


def cmd_down(root, args):
    env = load_env(root)
    if not env:
        raise SystemExit("no review environment in this worktree")
    report: dict[str, object] = {"gateway_stopped": stop_gateway(env)}
    ids = run(["docker", "ps", "-aq", "--filter", f"label={NAMESPACE_LABEL}={env['namespace']}"], cwd=root, check=False).stdout.split()
    if ids:
        run(["docker", "rm", "-f", *ids], cwd=root, check=False)
    report["containers_removed"] = len(ids)
    if not args.keep_images:
        for image in (env["supervisor_image"], env["sandbox_runtime_image"]):
            subprocess.run(["docker", "image", "rm", image], capture_output=True)
        report["images_removed"] = True
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    metadata = config_home / "openshell" / "gateways" / env["gateway"]
    if metadata.is_dir() and env["gateway"].startswith("review-"):
        shutil.rmtree(metadata)
    mise_local = root / "mise.local.toml"
    if mise_local.exists() and MARKER in mise_local.read_text():
        mise_local.unlink()
    gateway_state = Path(env["gateway_state_dir"])
    if gateway_state.is_dir():
        shutil.rmtree(gateway_state)
    (state_dir(root) / "env.json").unlink(missing_ok=True)
    (state_dir(root) / "USAGE.md").unlink(missing_ok=True)
    report["evidence_kept"] = env["evidence_dir"]
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Per-worktree OpenShell review environment: Docker gateway plus worktree-local CLI.")
    parser.add_argument("--worktree", default=".", help="Path inside the worktree (default: current directory)")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan", help="Read-only prerequisite check and setup cost estimate")
    plan.add_argument("--base", help="Base ref of the change, to recommend --rebuild-images")
    up = sub.add_parser("up", help="Build images, start the gateway in the background, wire up mise.local.toml")
    restart = sub.add_parser("restart", help="Restart the gateway, picking up gateway code changes")
    for p in (up, restart):
        p.add_argument("--rebuild-images", action="store_true", help="Rebuild supervisor and sandbox images from this worktree")
        p.add_argument("--timeout", type=int, default=45, help="Minutes to wait for readiness")
    status = sub.add_parser("status", help="Show gateway process, CLI status, and sandbox containers")
    status.add_argument("--smoke", action="store_true", help="Also create, run, and delete a throwaway sandbox")
    down = sub.add_parser("down", help="Remove everything the environment created except evidence")
    down.add_argument("--keep-images", action="store_true")
    args = parser.parse_args()

    root = worktree_root(Path(args.worktree).resolve())
    if not (root / "tasks" / "scripts" / "gateway-docker.sh").exists():
        raise SystemExit(f"{root} is not an OpenShell checkout")
    {"plan": cmd_plan, "up": cmd_up, "restart": cmd_restart, "status": cmd_status, "down": cmd_down}[args.command](root, args)


if __name__ == "__main__":
    sys.exit(main())
