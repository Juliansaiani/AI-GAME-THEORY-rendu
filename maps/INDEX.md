# Maps

The server sends the game map. These files support demonstrations and experiment review.

| Files | Purpose |
|---|---|
| `demo.xml`, `endgame.xml`, `recruitment.xml`, `tactics.xml` | Small demonstration cases |
| `experiments/thetrap.xml`, `experiments/testmap2.xml` | Supplied comparison maps |
| `experiments/pursuit.xml`, `experiments/distant-recruitment.xml` | Distant armies and objectives, 5 × 25 |
| `experiments/contact.xml` | Contact test |
| `experiments/diversity-a.xml`, `experiments/diversity-b.xml` | Additional comparison boards |
| `experiments/comparison.xml`, `experiments/confirmation.xml` | AB2 Controle development and confirmation |

- The [Alpha-Beta archive](../results/archives/alpha-beta.zip) preserves 46 XML files with 24 distinct contents. The nine included copies use LF line endings. [INDEX.json](../results/INDEX.json) records both published-file and original-archive hashes.
- [Supercomputer Centrale](../results/archives/supercomputer-centrale.zip) manifests contain 239 distinct initial boards across 3,724 jobs in `plan.jobs[*].map`. Reconstruct XML with `Position.from_dict` and `mapgen.write_map`.
- Several records can describe the same board. We compare distinct board identities when assessing map coverage.
- Separate training, validation and test sets require checks of board identities. Seed offsets can overlap, and related boards can have different identities.
