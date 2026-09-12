---
platform: 3d-multiplayer-game
generated: 2026-09-12
model: claude-fable-5
sources: ["Unity Netcode for GameObjects latency patterns docs (WebSearch 2026-09-12)", "gamedev.net netcode discussions (WebSearch 2026-09-12)", "standard netcode literature — prediction/reconciliation/lag compensation (model knowledge)", "model knowledge — claude-fable-5"]
---
# 3D multiplayer game — domain knowledge

## Correctness

- The server is authoritative: client input is a request, never a result.
  Validate movement, physics, ammo, cooldowns, and economy server-side; a
  client-reported position is a cheat vector, not a fact.
- Client-side prediction with server reconciliation: on a correction, replay
  the still-unacknowledged inputs on top of the server state — never snap and
  drop them.
- Interpolate remote entities from a snapshot buffer (~100 ms is the common
  default); extrapolate only as a bounded fallback and mark it visually
  debuggable.
- Lag compensation for hit registration rewinds server state by the shooter's
  latency, with a hard rewind cap (200–250 ms) so high-ping players cannot
  shoot into the past.
- Run the simulation on a fixed timestep decoupled from render frame rate
  (accumulator pattern); gameplay behavior must be identical at 30 and 240 fps.

## Performance targets

- Frame budget: p99 frame time ≤ 16.6 ms (60 fps floor) on min-spec hardware —
  measure with the engine profiler (Unity Profiler / Unreal Insights) as a
  frame-time percentile, never an average fps counter.
- Steady-state gameplay allocates zero bytes per frame: GC or hitch spikes are
  a frame-budget bug. Verify with the profiler's per-frame allocation view;
  pool projectiles, effects, and network buffers.
- Server tick 30–60 Hz sustained at max player count: tick computation fits the
  tick budget with headroom — load-test with headless bot clients before
  playtests.
- Bandwidth ≤ ~30 KB/s per client at full lobby: delta-compress snapshots and
  use interest management; measure with the netcode profiler.
- Playable at 100 ms RTT with 2% packet loss: verify the feel under network
  emulation (tc/netem, clumsy, or the engine's network simulator), not just on
  localhost.

## Security

- Never send the client data it should not render: interest management and
  server-side fog-of-war culling make wallhacks a data problem solved at the
  source, before any detection heuristic.
- Validate every inbound packet at the boundary — size, sequence, schema, and
  rate — and drop malformed traffic without crashing or logging per-packet at
  attack volume.
- Authenticate session join with server-issued tokens over encrypted transport
  (DTLS/QUIC or the engine's secure channel); never trust a bare client ID.
- Rate-limit actions server-side to humanly-possible bounds (fire rate,
  interaction distance) so speed and teleport hacks fail validation.

## Testing

- Headless-bot load tests at max player count are the tick-budget and soak
  harness: run hours-long sessions and graph tick time and memory for drift.
- Network emulation matrix in CI or nightly: latency, jitter, and loss
  combinations against the prediction/reconciliation path.
- Determinism tests where the design claims it: same input stream must produce
  the same state hash; alarm on snapshot divergence.
- Record-and-replay of real sessions for regression-testing gameplay bugs that
  only emerge from real input patterns.
- Real playtests are the honest feedback for feel — prediction smoothness and
  hit-registration fairness cannot be unit-tested into existence.

## Anti-patterns

- **Rubber-banding.** Symptom: players snap backwards under latency. Cause:
  server correction applied without replaying pending inputs. Fix: input-replay
  reconciliation, smoothing only small residual errors.
- **Client authority.** Symptom: speed/teleport/ammo hacks in the wild. Cause:
  server trusts client-simulated state. Fix: server-authoritative simulation
  with per-action validation.
- **Frame-coupled physics.** Symptom: jump heights or projectile behavior
  differ by frame rate. Cause: variable timestep simulation. Fix: fixed
  timestep with an accumulator; interpolate rendering.
- **Periodic hitch.** Symptom: a stutter every few seconds. Cause: per-frame
  allocations triggering GC, or synchronous asset loads mid-play. Fix: object
  pooling, preloading/async streaming; assert zero steady-state allocations in
  the profiler.

## Review checklist

- [ ] Every gameplay-affecting action validated server-side
- [ ] Reconciliation replays pending inputs; rewind cap stated and enforced
- [ ] p99 frame time within budget on min-spec; zero steady-state allocations
- [ ] Tick budget holds at max players under headless-bot load
- [ ] Feel verified under emulated 100 ms RTT + 2% loss, not just localhost
- [ ] Clients never receive state they should not be able to render
