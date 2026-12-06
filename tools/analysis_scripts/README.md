# Small analysis scripts (cloud sessions, 2026-12-03)

Scratch calculations written while preparing the review reports, kept for the record (no prices):

- `arith.py`, `arith2.py`: goal arithmetic (fair win rate of a +3% / -10% bracket, break-even win rates, detection-delay
  and small-sample bounds) used in docs/64, docs/70 and docs/73.
- `pp.py`, `dp.py`, `sim.py`, `sim2.py`: chance that a year passes all four goals from monthly outcome categories
  (closed form, dynamic program and simulation), used in the RL and deep-learning reviews.
- `gen_methods.py`: generator of the old "Methods tested, by field" table on the research-phase page, replaced on
  2026-12-05 by `src/site_research_phase/build_research_phase.py` and `catalogue.json`.

Moved into the repository on 2026-12-06 so that no project file stays only in the cloud.
