---
lens: security
intent: plan-time threat questions: trust boundaries, authn/z, data exposure, abuse cases
generated: 2026-10-03
model: claude-fable-5-1
sources: ["OWASP Threat Modeling Cheat Sheet — the four questions, STRIDE per data flow (WebSearch 2026-10-03; fetch blocked by the sandbox firewall, content from the search summary and model knowledge)", "Threat Modeling Manifesto — what are we working on / what can go wrong / what are we going to do / did we do a good enough job (WebSearch 2026-10-03)", "docs/SECURITY_PRINCIPLES.md (read in full; this starter adds only plan-time threat questions it does not carry)", "model knowledge — claude-fable-5-1"]
---
# Security — lens

## Plan-time
- Which assets from `## Project specifics` does the plan touch, and through which entry points does data cross a trust boundary to reach them (crossings as docs/SECURITY_PRINCIPLES.md § Trust-boundary validation defines them)? Count the crossings the plan adds or changes; an asset reached through a crossing the plan does not list is the finding.
- Per crossing, which of spoofing, tampering, repudiation, information disclosure, denial of service and elevation of privilege applies, and for each applicable one does the plan name the control (the function, check or permission that stops it) or write "accepted" with a reason? Count the threats that have neither.
- Of those cells, three need more than a named control: elevation of privilege and spoofing need, per operation the plan adds, the one check that decides who may invoke it ("anyone who can reach it" is legal only stated as a decision with the reason it is safe); information disclosure needs, per destination data newly reaches (§ Secrets handling's surfaces plus a subagent's context), its sensitivity and its readers named; denial of service needs the trigger named — who can drive the cost without authorisation, and the rate bound with its NUMBER (the size/count ceiling and its behaviour at the limit are performance Q5's, the timeout resilience Q4's — not asked again here).
- Does `## Tests` run a hostile input against each named control, not only the legitimate path? Count the controls with none.
Depth: docs/SECURITY_PRINCIPLES.md (the five security lenses)
Self-report: the count of trust-boundary crossings the plan adds or changes, and the one threat accepted without a control (or "none", naming the control per crossing).

## Project specifics
- assets: the adopter repos that vendor `bin/af` and `af_lib/` and run af check in their git hooks and CI
- trust boundaries: a PR-supplied test: string meeting checks._argv (no shell), the pre-commit/pre-push hooks and the CI job reading repository content, the SessionStart hook injecting af status into the agent's context
- threat actors: a feature file, BACKLOG line or lens doc planted in a PR to steer a session or the verifier; a contributor bypassing the hooks with --no-verify
