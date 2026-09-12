---
platform: audio-application
generated: 2026-09-12
model: claude-fable-5
sources: ["Ross Bencina — Real-time audio programming 101: time waits for nothing (WebSearch 2026-09-12)", "lock-free audio-thread discussions, RustAudio/analog.com (WebSearch 2026-09-12)", "JUCE / CoreAudio real-time conventions (model knowledge)", "model knowledge — claude-fable-5"]
---
# Audio application — domain knowledge

## Correctness

- Never allocate, lock, block, or perform I/O on the audio thread: no
  malloc/new or container growth, no mutex, no file/network/logging, no
  language-runtime calls with unbounded latency. Cross-thread communication
  goes through lock-free SPSC ring buffers and atomics only.
- Preallocate all DSP state at initialization for the maximum supported buffer
  size and sample rate; handle sample-rate and buffer-size changes outside the
  render callback, never inside it.
- Smooth every audible parameter change with a ramp (typically 5–50 ms) or
  crossfade — an instantaneous coefficient jump is a click, which is a
  correctness bug in audio.
- Enable FTZ/DAZ (flush denormals) on the audio thread; decaying feedback
  tails otherwise hit denormal territory and burn CPU.
- Process correctly at every host buffer size, including 1-sample and
  non-power-of-two blocks: output must be bit-identical regardless of how the
  host splits blocks.

## Performance targets

- Callback CPU: process one block in ≤ 50% of its real-time budget on target
  hardware (a 64-sample block at 48 kHz is a 1.33 ms deadline) — measure a
  per-block timing histogram and judge p99, never the mean or the host's
  averaged CPU meter.
- Zero missed deadlines: no dropouts/xruns in a 1-hour soak at the smallest
  supported buffer (64 samples) — count via CoreAudio overload callbacks or
  the JACK/ALSA xrun counter.
- Round-trip latency budget stated per product (≤ 10 ms for interactive
  monitoring paths) — measure with a loopback tool such as RTL Utility, not by
  adding up nominal buffer sizes.
- Zero allocations in the callback, verified mechanically: run debug builds
  with a real-time-safety checker (RTSan, or malloc-interception asserts) so a
  hidden allocation fails a test instead of clicking on stage.

## Security

- A plugin runs inside the host's process: never crash the host. Validate
  every host-provided buffer pointer, channel count, and block size at the
  callback boundary; clamp NaN/Inf outputs and report out-of-band.
- Treat preset, session, and sample files as untrusted input: bounds-check and
  version-check on parse, reject oversized or malformed data with a clear
  error — a corrupt preset must never execute or overflow.
- Keep licensing and telemetry entirely off the render path and
  failure-tolerant: an unreachable license server may degrade features, never
  audio.

## Testing

- Offline render tests: known input through the DSP produces golden output
  within a stated tolerance; a null test against a reference implementation
  catches drift.
- Automation torture: sweep every parameter at audio rate while rendering;
  assert no NaN/Inf and no click-class discontinuities (derivative threshold
  on the output).
- Host matrix: run pluginval at strictness 10 for VST3/AU builds and validate
  in at least two real hosts — hosts disagree about lifecycle and buffer
  behavior.
- Buffer-size × sample-rate matrix including odd block sizes (1, 33, 4096) and
  mid-stream rate changes.
- Soak under ThreadSanitizer plus an RT-safety checker to catch the lock or
  allocation that only bites under load.

## Anti-patterns

- **Click on parameter change.** Symptom: audible tick when turning a knob.
  Cause: instantaneous coefficient jump. Fix: ramp/smooth the parameter or
  crossfade between filter states.
- **Random dropouts under load.** Symptom: intermittent glitches that vanish
  in debugging. Cause: hidden allocation or a mutex shared with the UI thread
  (priority inversion). Fix: lock-free queues; audit with an RT sanitizer.
- **CPU spike on silence.** Symptom: CPU climbs as audio fades out. Cause:
  denormals in feedback paths. Fix: FTZ/DAZ flags plus tiny DC injection where
  needed.
- **Works at 512, breaks at 64.** Symptom: passes the dev machine, glitches in
  the studio. Cause: implicit assumptions about block size or headroom tested
  at one comfortable setting. Fix: the buffer-size matrix above, run in CI.

## Review checklist

- [ ] No allocation, lock, blocking call, or I/O reachable from the callback
- [ ] All DSP state preallocated; rate/size changes handled off-thread
- [ ] Every audible parameter smoothed; null test passes
- [ ] p99 block time ≤ 50% of budget; 1-hour soak at 64 samples with zero xruns
- [ ] Preset/session parsing bounds-checked and version-checked
- [ ] pluginval (strictness 10) green across supported formats
