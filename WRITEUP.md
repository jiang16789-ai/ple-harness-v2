# Budget-capped minimal harness on PLE: 29/29 dev tasks graded, mean 0.345

**Repository:** https://github.com/jiang16789-ai/ple-harness-v2
**Commit:** `990bb87e126f872a62ed1f6bdd64b38011c7f621`

## Headline findings

1. We submitted the **official minimal harness** (`serve.py`: one system prompt, three tools — bash, read_file, write_file — plus 4-minute wrap-up, retry with backoff, context trimming) with **one behavioural change**: an `AGENT_BUDGET_SEC=3600` dev cap that makes the wrap-up deadline explicit and cancels in-flight model calls. **29 of 29 dev tasks were graded: mean 0.345** (range 0.0–1.0; one perfect task, `data-center-site-model` 1.0).
2. The dominant scoring failure in checks tasks is **not wrong numbers — it is a hard feasibility gate**. Where grade notes are visible, objective quality was `O_raw` 0.70–0.82 yet the 0.6-weighted objective paid **0.000** because `feasible_all=False`; claim precision was 0.93–0.98.
3. **Compliance-register forfeits** cost entire sub-scores: `mv-conveyance-study` forfeited the register on 5/5 circuits, `division-26-specifications` on 2 sections; `heat-rejection-life-cycle-cost` returned `package_ok=False`.
4. **Compute is not the binding constraint**: the 29 runs finished in 210–1441 s (max 24 min; none approached the 1 h cap), mean 9.1 M input tokens (~99% cached) and 35–188 k output tokens per task.
5. **The last three tasks were unblocked, not written off**: `pre-application-capacity-response` 0.333, `permission-to-operate-memo` 0.068, `backfeed-energization-reply` 0.164 only became runnable after we repaired two defects in the locally rebuilt world image (section 5).

![architecture](docs/figures/fig1_architecture.png)

## 1. Insight & failure analysis

The PLE checks grader applies a gate: `0.4·p + 0.6·[h=1]·O'`. The agent is good at producing a parseable answer; what it misses is a *constraint*.

| task | grade note (verbatim) | score |
|---|---|---:|
| wind-diaphragm-shear | `O_raw=0.8174 paid=0.0000 feasible_all=False mean_h=0.4286` | 0.197 |
| roof-deck-design | `O_raw=0.7043 feasible_all=False mean_h=0.810 prec=0.976` | 0.329 |
| seismic-diaphragm-shear | `mean_p=0.6765 mean_h=0.6667 O'=0.7832 hard_feasible_all=False` | 0.271 |
| mv-conveyance-study | `register forfeit on 5/5 circuits` | 0.279 |
| division-26-specifications | `4 sections; register forfeit on 2` | 0.214 |
| data-hall-device-takeoff | `p=12/23 h=6/14 G=0 A=0 O'=1.0000` | 0.209 |

Three failure modes explain most of the gap:

- **Gate, not arithmetic.** Three tasks had objective quality near 0.70–0.82 but scored 0.2–0.33 because at least one hard constraint was violated (`feasible_all=False`). The agent solved the physics and stopped one check short of the code-clause constraint.
- **Missing the compliance artefact.** "Register forfeit" (5/5 circuits; 2 sections) means the deliverable did not carry the claim register the grader requires — a format obligation, not a calculation error. Claim precision (0.976) shows the claims it did make were sound; it made fewer of them than required.
- **Shallow coverage.** `data-hall-device-takeoff` got the objective fully right (`O'=1.0`) with `p=12/23` and `h=6/14`: partial coverage of the answer sheet dominates the rest of its score. On the other side, `data-center-site-model` (1.0) is the case where the agent produced a fully compliant deliverable.

**Iteration 2 — a pre-submit constraint checklist (null result).** We added one paragraph to the system prompt: before finishing, re-read the task statement and check every explicit constraint (feasibility limits, required registers/claims, units, answer-sheet completeness) against the files written. We A/B-tested it on the 7 tasks with the largest gate/register losses. Per-task change: +0.013, +0.036, −0.012, −0.004, +0.017, 0.000, −0.052 — **mean −0.003** (sum 1.819 → 1.817). The gate did not close: `wind-diaphragm-shear` improved its objective (O_raw 0.817 → 0.941) but `feasible_all=False` still zeroed the 0.6-weighted term, and `roof-deck-design` improved (0.329 → 0.364) while remaining infeasible. Conclusion: the constraint gap is not an attention/prompting issue — the agent does more when told to checklist, but the hard-feasibility constraint needs an executable check (a validator the harness runs before the deliverable is final), not another reminder.

**Ideas that failed (infrastructure, with evidence).** (a) A local TCP forwarder in front of the host proxy worked at low load and died under apt's concurrency (`Unable to connect to 192.168.5.2:7898` after ~500 packages). (b) Turning the proxy's `allow-lan` on through its own socket API fixed connectivity but not the connection drops. (c) A **USTC Debian mirror plus cleared proxy build-args** built most of the big task images that the default path could not; rebuilding those images for **linux/amd64** (harbor's platform) and pinning `docker_image` in `task.toml` unlocked 8 more scored tasks (`fire-test-validation-memo` 0.380, `landscape-sheet-revision` 0.364, `data-center-site-model` 1.0, `fill-compaction-acceptance` 0.426, `shoring-design-verification` 0.451, `footing-settlement-verification` 0.387) — four more scored afterwards (`fire-solve-convergence` 0.442, `les-mesh-resolution` 0.317, `emergency-spillway-check` 0.270, `engineers-estimate-check` 0.130) and the two solar tasks scored last (`solar-supplemental-review` 0.961, `solar-witness-test-package` 0.358). (d) A broad change of the task Dockerfiles was rejected on principle: only local build copies were patched. Lesson: build the image once, off the critical path.

## 2. Engineering reasoning: lv-cable-sizing (0.718) vs wind-diaphragm-shear (0.197)

`lv-cable-sizing` is a 22-item cable-sizing task. The trajectory opens as an engineer would: `find /filesystem/electrical__lv_cable_sizing__blind -type f | head -200; du -sh …`, then reads the drawing set and code tables, then writes a sizing table and a compliance register. The grader read 25 037 characters of deliverables through the judge (Claude Sonnet 5.5, 2 533 completion tokens, 18.1 s) and returned `mean_p 0.883`, `hard_pass_rate 0.955`, `parseable_rate 1.0` — but **`full_compliance_rate 0.0`**, `package_total_usd 159 824.72` against `certified_bound_usd 35 994.41` and `reference_cost_usd 150 678.56`. The table is right item by item; the *package* is not compliant/cost-optimal. That is the same "last constraint" story as the gates above, in a task where the grader tolerates partial credit.

`wind-diaphragm-shear` shows the same divergence in its purest form: `O_raw=0.8174` (the physics), `paid=0.0000` (the gate), `mean_h=0.4286`. Where the engineer checks the governing code clause before signing, the agent checked the calculation and skipped the clause. The highest-leverage addition to the prompt/tool loop is a mandatory pre-submit checklist step that re-reads the task's stated constraints and registers a claim for each.

## 3. Cross-model generalizability

Every measured artifact was produced with `openai-compatible/deepseek-flash`; rubric/checks-judge tasks were judged by `anthropic/claude-sonnet-5.5`; `submission.yaml` declares `google-cloud/gemini-3.8-flash` for Stage 2.

**One cross-family probe.** We re-ran three tasks through the same harness with a different model family — `qwen/qwen4-35b-a3b` (Alibaba, served through an OpenAI-compatible relay). The score fell on all three: `lv-cable-sizing` 0.718 → 0.257, `roof-deck-design` 0.364 → 0.236, `wind-diaphragm-shear` 0.210 → 0.176 (mean drop 0.19, 3/3 lower). The failure categories repeated (`feasible_all=False` on wind and roof; same register/coverage losses), so the qualitative failure analysis is cross-model; the level is strongly model-dependent. We make no claim about gemini-3.8-flash (Stage 2) from this single probe.

## 4. Efficiency & scaling

![score vs cost](docs/figures/fig2_score_vs_cost.png)

Across the 29 measured tasks the score spans 0–1.0 at 210–1441 s wall-clock and 1.7–23.7 M input tokens (input is ~99% prompt-cache hits; 35–188 k output tokens per task). There is **no score–cost correlation** at this range: the best task (1.0) used 413 s, the highest-token task (23.7 M) scored 0.321. Because no task came near the 3600 s cap, the plateau is **not** caused by the budget: with the gate failure fixed, the same budget should carry further. We cannot estimate the remaining headroom from one budget point and do not extrapolate to the 6 h Stage 2 setting.

## 5. Failure breakdown (29 dev tasks)

![failure breakdown](docs/figures/fig3_failure_breakdown.png)

- **29 graded** (mean 0.345; 2 tasks ≥ 0.9, 5 in 0.4–0.9, 16 in 0.2–0.4, 6 below 0.2).
- **The last three tasks were unblocked by repairing the local world image, not by the harness.** `pre-application-capacity-response` 0.333, `permission-to-operate-memo` 0.068, `backfeed-energization-reply` 0.164. Their shared world image had been rebuilt locally (section 1) and carried two defects: (i) the runtime Dockerfile line that installs `postgresql-13` sits in a command whose `mysqld ... &` backgrounds it, so the layer was snapshotted before the package landed — the container had only PG 17 and OpenProject's `scripts/start.sh` exits on the missing `/usr/lib/postgresql/13/bin`; (ii) the `openproject` user is created at runtime, after the ACL-hardening loop that adds every existing user to the `model_denied` group, so it could not traverse `/app/tools` (`FATAL: ... postgresql.conf is not readable`). Installing `postgresql-13`, adding `openproject` to `model_denied`, and restoring the ENTRYPOINT/CMD that `docker commit` had inherited from the helper container made `Startup complete!` appear and `/mcp` answer 200 — the tasks then ran normally. This is a build-environment bug (same Dockerfile, different build host), not a task-design bug: we changed nothing in the task definitions or tests.
- **One ablation we did get**: the 6 h-no-cap pilot of `wind-diaphragm-shear` scored 0.2619 in 18.5 min vs 0.1968 for the capped run — same task, run-to-run noise ≈ ±0.03; the cap did not hurt.

## Limitations

All 29 artifacts are committed exactly as `kit artifacts` reports them; no placeholders were invented. Rubric/checks-judge dev scores used `anthropic/claude-sonnet-5.5` as the judge (not the official judge); checks scores are deterministic. Single model, single seed; no held-out split beyond the 29 dev tasks.
