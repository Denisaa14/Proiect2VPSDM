"""Rebuild M2 reports offline, without overwriting historical M1 outputs."""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
M2_REPORTS = (
    "m2_check_text_score.json", "table_scores.json", "citation_scores.json",
    "chunking_scores.json", "context_budget.json", "context_budget_512.json",
    "eval_m2.csv"
)


def run(cwd, *args):
    print("python " + " ".join(args), flush=True)
    subprocess.run([sys.executable, *args], cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-tests", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="student_c_m2_") as folder:
        stage = Path(folder)
        # Reuse the same relative paths expected by existing evaluators.
        for rel in ("student_c/src", "student_c/gold", "shared/handouts",
                    "student_a/results", "student_b/out", "student_b/member_b/gold"):
            shutil.copytree(REPO / rel, stage / rel,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        rel = Path("student_b/results/student_b_tmr.json")
        (stage / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, stage / rel)
        work = stage / "student_c"
        results = work / "results"
        results.mkdir()
        run(work, "-m", "src.scorer")
        # scorer.py still writes its M1 filename; redirect only the generated copy.
        (results / "score_seed.json").rename(results / "m2_check_text_score.json")
        run(work, "-m", "src.table_scorer")
        run(work, "-m", "src.citation_scorer")
        run(work, "-m", "src.chunking_scorer")
        run(work, "-m", "src.context_budget", "--context-tokens", "1024",
            "--instruction-tokens", "256", "--response-tokens", "256")
        (results / "context_budget.json").rename(results / "context_budget_512.json")
        run(work, "-m", "src.context_budget")
        run(work, "-m", "src.eval_compare")
        if args.with_tests:
            shutil.copytree(ROOT / "tests", work / "tests",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            run(work, "-m", "pytest", "tests", "-v")
        # Publish only M2 reports, only after the commands succeeded.
        for name in M2_REPORTS:
            if not (results / name).is_file():
                raise FileNotFoundError(results / name)
        (ROOT / "results").mkdir(exist_ok=True)
        for name in M2_REPORTS:
            shutil.copy2(results / name, ROOT / "results" / name)
    print("M2 reports regenerated; historical M1 files left unchanged.")


if __name__ == "__main__":
    main()
