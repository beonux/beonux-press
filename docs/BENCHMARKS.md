# beonux-press · verification notes

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Live USB startup | 60-second goal, no measured result | Record the exact image and hardware |

Verify links, inspect the release feed and record timings from three cold boots. List the USB model, firmware, CPU and the moment the launcher accepts input. Keep the [draft announcement](../press-release/beonux-v0.0.1-launch.md), [briefing](../briefing-deck/beonux-briefing-deck.md) and fact sheet consistent.

Record the commit with `git rev-parse HEAD`, the environment and the complete output. A successful source check cannot establish desktop speed, hardware compatibility or recovery after a power loss.

## Speed, 29 December 2026

Measured on a quiet Mac with an Apple M1 Pro. Each step ran five times, and the middle time counts. `python3 scripts/bench.py record` writes these figures to `data/bench.json`.

| Step | Time |
| :--- | ---: |
| Build the site | 8,959 ms |
| Make the search index | 127 ms |
| Compare the documents | 121 ms |
| Start a small check | 25 ms |

The next table gives the speed score of Lighthouse out of 100, on a simulated phone, for each run. The pages came from this Mac, so the public website may score otherwise.

| Page | Score | Main picture or text shown |
| :--- | ---: | ---: |
| English homepage | 99, 99, 99 | 1.9 s |
| French homepage | 100, 99, 99 | 1.9 s |
| Picture gallery, English | 97, 97, 97 | 2.5 s |
| Picture gallery, French | 97, 97, 97 | 2.5 s |

Every other page scored 99 or 100. The gallery stays below 99 because its pictures are 1,280 pixels wide. They are drafts; give the new ones a copy of 640 pixels for phones. On a simulated computer, both homepages scored 100. Accessibility, best practice and search scored 100 on every page meant for search.
