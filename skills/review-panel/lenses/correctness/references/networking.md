# Networking and streaming review

Use this reference for sockets, HTTP, RPCs, streaming protocols, proxies, connection pools, framing, or transport shutdown.

## Model the layers

Keep these scopes separate:

```text
application message -> local queue -> protocol frame -> socket buffer -> peer
logical session -> RPC stream -> reusable channel -> physical connection
```

An operation completing at one layer does not prove completion at the next. For every send, identify whether success means accepted by a local queue, written to the transport, acknowledged by the protocol, or observed by the peer.

## Trace terminal delivery

Review close, half-close, cancellation, reset, timeout, and drop as distinct transitions. For a final message followed by teardown, ask:

- Which handles remain alive while buffered data drains?
- Does dropping a request or response handle cancel the whole stream?
- Can a reset discard queued data?
- Does the peer acknowledge the final application message?
- If delivery is best effort, do callers and tests treat it as guaranteed?
- Does graceful server shutdown wait for a client connection or stream that the same task still owns?

Treat `send().await` according to its documented boundary. Sending into an async channel often proves only local enqueue. Do not infer peer delivery without an acknowledgement, protocol guarantee, or decisive transport trace.

Prefer a graceful streaming close that sends the terminal message, closes the request side, and retains or drains the response side until EOF or a bounded timeout. Do not use sleeps to create a delivery guarantee.

## Check flow control and scheduling

Trace ordering, backpressure, capacity, flush behavior, multiplexing, and task wakeups. Exercise zero capacity, a slow peer, buffered frames, concurrent close, peer-first close, and cancellation during partial progress when those states are reachable.

For latency-sensitive TCP streams, check whether the project disables Nagle's algorithm. Do not apply TCP rules to Unix domain sockets.

## Review tests

Tests should observe protocol state rather than assume a task has run. Require an outer timeout for every receive, join, drain, or shutdown that can wait forever. A timeout limits damage but does not repair an ambiguous lifecycle.

When a test uses an in-process server, inventory every client, channel, stream, sender, receiver, and spawned task before awaiting graceful shutdown. Verify cleanup in both success and failure paths.

Use stress or repeated runs for suspected races. A short sleep may help prove a scheduling race during diagnosis, but remove it from the final fix.
