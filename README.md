# Structural Redundancy Filtering for Multi-Arm Coordinated Motion Planning

Research workspace for a master's thesis on broad-phase collision detection filtering for TPG-based coordinated multi-arm motion planners.

- Upstream: [intelligent-control-lab/APEX-MR](https://github.com/intelligent-control-lab/APEX-MR)
- Baseline paper: Huang et al., *APEX-MR*, RSS 2025 ([arXiv:2503.15836](https://arxiv.org/abs/2503.15836))
- Author: Po-Yi Chen (M11415050), NTUST CSIE

## Repository layout

```
paper/                LaTeX source, figures, bibliography
code_edit/            Standalone cascade filter + benchmarks (C++)
experiments/          Experiment log, baseline numbers, run SOP
meetings/             Advisor meeting notes and slide drafts
scripts/              Docker and WSL setup scripts
backups/              Dated backups of modified source files
INSTALL.md            WSL2 + Docker + Gurobi setup steps
CHEATSHEET.md         Common commands
TROUBLESHOOTING.md    Known issues and fixes
```

## Status (2026-12)

The paper is in late-stage polish. §1 Introduction, §2 Related Work, §3 Method, §4 Experiments, and §5 Limitations are complete. §5.1 Generalization, §5.3 Future Work, §6 Conclusion, Abstract, and Keywords are pending. Target venue: ICAR 2027 (submission deadline March 21, 2027).

## Reproducing the APEX-MR benchmark

Setup is documented in `INSTALL.md`. Short version:

```bash
# Inside WSL
cd ~/APEX-MR
bash docker/run.sh                 # launches container with Gurobi
source devel/setup.bash
roslaunch apex_mr demo.launch task:=cliff
```

The cascade filter integration lives in the APEX-MR source under `src/kinetic_cascade/`. Filter on/off is controlled by the `aabb_enabled` ROS parameter.

## Notes

- Code runs inside WSL at `~/APEX-MR/` (Docker I/O is slow on `/mnt/d/`). This workspace folder on Windows holds the paper, scripts, and notes.
- Gurobi uses a WLS Academic License. The license file is not tracked in this repository.
