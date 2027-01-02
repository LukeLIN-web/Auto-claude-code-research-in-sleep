---
name: eval-speedup-survey
description: Find ways to make a simulation benchmark's evaluation run faster without changing what the policy sees. Break down where one of the project's own episodes spends its time. Search the benchmark's code, issues and PRs, other teams' adapters and papers for parallel, batch and rendering options. Sort each option into "changes only how runs are executed" or "changes the model's input", and record the verdicts on that benchmark's page. Use when the user says 有啥加速方法、提速、评测太慢、一张卡放几个仿真、搜一搜 benchmark 的加速、"speed up the eval", "how many sims per GPU". Not for speeding up a model server (serving flags, speculative decoding) or training throughput.
---

# Evaluation speedup survey

A speedup counts only if the policy receives the same inputs and the scorer reads the same state. Anything else is a protocol change, however much faster it is.

## Steps

1. **Read what the project already answered, before any log or code.** Grep the benchmark's own page for its speed section and the project's notes for the simulator's name. Read also the pages of other benchmarks built on the same simulator or codebase (a skip already proven there needs only a short recheck here) and the result pages that report per-episode seconds. Search only what they leave open. If the project has a rule for measuring before long runs, follow it for every measurement below instead of restating it.

2. **Size the evaluation before speeding it up.** Ask what it decides.
   - An evaluation inside training or method development (which checkpoint, did this round help, go on or stop) only has to tell better from worse. Work out how many episodes that takes from the paired flip rate of earlier runs, stop there, and keep it inside the project's cap on cards and wall clock. Set the size before any result is read. When cutting, keep the number of independent units the test runs on (requests, tasks) and cut repeats and episodes per unit first.
   - An evaluation the paper must have runs at its full protocol. No cap shrinks it; only the speedups below apply.

3. **Break down one of the project's own episodes** run with the configuration the full run will use. Read existing logs first. Run one or two episodes only when the logs don't answer:
   - Wall-clock shares: simulator stepping and rendering, model thinking, tool calls (perception, planning), startup (simulator launch, scene build), saving, and waiting on other episodes in a batch that steps in lockstep.
   - Render passes per control step (cameras × modalities, with one segmentation pass per tracked object) against the passes the policy reads. An interface that sends one action at a time renders everything on every step. Images nobody read turned up on four benchmarks so far; dropping them cut one run from 51 minutes to 3. They may go only if the images that are read stay byte-identical (step 5): on two of the four they did not, and the renders stayed.
   - Per process: GPU memory, GPU utilisation, CPU cores (`ps -o pcpu,nlwp`) and host RAM.
   - Whether an episode ends as soon as it can, with no idle steps after the agent is done.
   - Rendering apart from physics. Measure it on a tool that does no planning or perception (a return-to-home, a gripper command): its time minus the logged physics time, per action. A regression of tool time on action count charges planning to rendering and can overstate it several times.
   - Work repeated for every episode before the policy starts: scene build, a scripted expert replayed to prove the seed solvable, asset checks. When many versions run on the same seeds, count how often the same replay is paid for.
   - How busy each shared service is: the seconds its own log reports, summed over all requests, over the run's wall clock. A service that handles one request at a time is a bottleneck only when that share is high.
   - Wall-clock limits inside the harness (a program stopped after so many seconds without an action, an episode deadline). Slower simulators trip them more often, and the agent then sees a different result.
   - Whether the simulator stands still while the agent thinks. If it keeps stepping in wall-clock time, anything that changes wall-clock speed (more simulators per card, a slower card, a busier model server) changes what the agent sees, so those options start as unclear.

   Then work out the card ratio: one simulator keeps the model server busy for (model seconds ÷ episode seconds) of the time, so a server that carries k requests at once feeds about k ÷ that share of simulators. When the policy server and the simulators sit on different cards, put several simulator cards behind one server before adding servers.

   A simulator that leaves most of the card idle points to several simulators per card. A card the simulators already saturate points to CUDA MPS, or to nothing.

4. **Search the benchmark's own sources.**
   - **Code**, at the pinned commit and at the latest main. Grep the launchers and the env for:
     - batch or multi-env modes, worker counts and multi-GPU sweeps;
     - task ordering, renderer and camera settings, headless flags and video writing.

     Read the commits made since the pinned one.
   - **The project's own launch settings against the benchmark's defaults** (simulator processes per card, workers, batch size). A project value below the official default is the first candidate; find out why it was set before changing it.
   - **The repo's own adapters.** Find out which policies turn a batch mode on and which keep it off. When agent-style adapters all keep it off, find out why.
   - **Issues and PRs.** Run `gh search issues --repo <owner/repo> "<keyword>"` and `gh search prs` for speed, slow, parallel, num_envs, batch, render, fps, multi gpu, memory, hang, crash and timeout. Read each relevant one in full with `gh issue view <n> --comments`. Maintainer replies often say that a feature is internal-only or that a bug is upstream.
   - **Other teams.** Look at papers and repos that report results on this benchmark: GPUs, hours and parallel setup. Read the simulator's known-issues and performance docs.

5. **Sort every candidate** with one test: does anything the policy receives change, or anything the scorer reads?
   - **Changes only how runs are executed.** Examples:
     - more simulator processes per card, CUDA MPS, or sharding across cards;
     - task ordering (longest first, using the benchmark's own runtime table if it has one), shared work queues, retries and resuming;
     - skipping work whose output is overwritten before anything reads it, such as the cameras rendered after every action when the agent looks only between motions. Check that the policy's inputs at every query are byte-identical with and without the skip, against two unchanged runs that show whether the simulator repeats itself at all. Keep any random draw the skipped call makes (light flicker, noise), or everything after it shifts.
   - **Changes the model's input or the protocol.** Examples:
     - renderer, resolution, camera, physics rate, solver settings and image transforms;
     - dropping outputs the benchmark officially records;
     - a batch mode that runs several copies of a task in one process, when the copies render differently, crash at scale, or change what the agent sees between its queries.
   - **Unclear.** Write down the check that would settle it.

   Adopt only the first kind. Record the second kind with its reason and leave it alone, even when it would be the biggest gain.

6. **Record the hazards that a parallel run would hit.** Look in the issues for hangs on a task, crashes at N copies and resource leaks. Look in the launchers for cross-process interference such as broad kills, shared fixed paths and shared network or middleware ids. When the benchmark is also scored on an online platform, compare its limits (time per reply, keepalive) with the local launcher's: a looser local limit hides failures the platform would count. Give each hazard its status and source, and make the full run's watcher flag it.

7. **Adopt and measure.**
   - Add each acquisition-only change as a launcher option, not as a code fork.
   - Measure with the full run's configuration: the same tasks at 1 and at N simulators per card. Report seconds per step and episodes per card-hour, and check that inputs and scores are unchanged. Compare the count of wall-clock timeouts as well: if it rises with N, N is too high.
   - Re-estimate the full run's card-hours from the measured throughput.
   - Leave a run already under way as it is unless the time saved on what remains clearly exceeds the restart. A change that touches the interface never goes into the middle of a run: write it up for the next launch.

8. **Write the results on the benchmark's own page, and only there.** Give it one speed section, using the page's own table numbering. The section holds:
   - where one episode's time goes;
   - each candidate with its class, its source (issue or PR number, or file and commit) and its verdict;
   - what was adopted (commit) and the measured gain.

   If the benchmark has no page yet, create one next to the other benchmark pages, in their format. Benchmark-specific findings belong in neither this skill nor memory.

## Reporting back

Lead with what changes the decision: simulators per card and the full run's card-hours. Then list the candidates turned down and why, then the hazards, with a link to each source.
