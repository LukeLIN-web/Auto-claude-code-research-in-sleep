# Running a mixed row uniformly

One item per row that uses a step in only some of its columns (user 2026-12-22). It:
- lists the row's columns against its steps, and the readings that already exist with each step on and off;
- picks the one configuration the main tables keep: the best among those every column can run, so a step some column cannot take is left out of it. Decide it here and say why; do not list the configurations for the user to choose from;
- moves the other configurations to one separate ablation table, each on one or two benchmarks where its step applies. Existing readings fill it; launch a run only for a configuration that has none, and never to fill its other columns (user 2026-12-22: 「不用三行填满……另外两个方法 跑一两个 benchmark 单独消融表 就行了」);
- runs the cells the main row lacks, each under its column's protocol. Where the step can be shown to have changed nothing in a run (a repair layer that never fired), the existing reading fills the cell with no new run;
- then sets the main tables to that one row, removes the marks and their caption sentences, and rewrites every claim that read the mixed row to what the uniform row's tests support.

These cells are missing numbers of our own row, not an ablation arm, which is why the item needs no question to the user.
