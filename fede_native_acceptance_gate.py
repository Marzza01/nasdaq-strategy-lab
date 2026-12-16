"""Sequential native acceptance of the five Fede research capabilities.

Run in a clean checkout with installed dependencies and a graphical display:
  python -I -B fede_native_acceptance_gate.py --expected-head FULL_SHA --output /outside/repo/result.json
No install, download, order execution, CI dispatch or source certification.
"""
import argparse
import json
import importlib
import platform
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

GROUPS = {
    "blocks": (
        "test_fede_block_geometry_tool", "test_fede_block_selection_replay",
        "test_fede_block_replay_cli", "test_fede_m1_block_workflow",
        "test_fede_m1_block_replay_binding",
        "test_fede_m1_integrated_review", "test_fede_m1_block_sqlite",
    ),
    "take_profit": (
        "test_fede_m1_objective_path_attachment", "test_fede_m2_objective_path_attachment",
        "test_fede_m3_objective_path_attachment", "test_fede_m1_target_offset_review",
        "test_fede_m1_target_offset_integrity", "test_fede_m1_tp_sqlite",
        "test_fede_m23_target_offset_review", "test_fede_m23_target_offset_integrity",
        "test_fede_m23_tp_sqlite", "test_fede_m1_target_offset_cli",
        "test_fede_m1_target_offset_store", "test_fede_m1_target_offset_ui",
        "test_fede_m23_target_offset_store", "test_fede_m23_target_offset_panel",
    ),
    "stop_loss": (
        "test_fede_2026_m1_objective_risk_binding", "test_fede_stop_reference_review",
        "test_fede_m1_stop_attachment", "test_fede_m1_stop_sqlite",
        "test_fede_m23_stop_attachment", "test_fede_m23_stop_native_binding",
        "test_fede_m23_stop_sqlite", "test_fede_2026_m1_stop_geometry",
        "test_fede_m2_economic418", "test_fede_m3_economic421",
        "test_fede_m3_half_economic435", "test_fede_stop_panel_routing",
    ),
    "break_even": (
        "test_fede_mnq_position_economics", "test_fede_mnq_break_even_review",
        "test_fede_mnq_fifo_break_even", "test_fede_saved_fifo_break_even",
        "test_fede_partial_journal_store", "test_fede_partial_be_panel",
        "test_fede_partial_entry_review", "test_fede_mnq_risk_arithmetic",
    ),
    "multi_order_risk": (
        "test_fede_mnq_multi_order_risk", "test_fede_saved_multi_order_risk",
        "test_fede_partial_multi_risk_panel", "test_fede_2026_session_budget_review",
        "test_fede_2026_partial_budget_review", "test_fede_partial_journal_lifecycle",
    ),
}


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def verify_checkout(root, expected_head):
    if len(expected_head) != 40 or any(c not in "0123456789abcdef" for c in expected_head):
        raise ValueError("Explicit full lowercase commit SHA required")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Run from the repository root")
    if git(root, "rev-parse", "HEAD") != expected_head:
        raise ValueError("Checkout HEAD differs from expected commit")
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Clean checkout required")


class GateResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.passed=0

    def addSuccess(self,test):
        super().addSuccess(test)
        self.passed+=1


def summarize(result):
    counts = dict(tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                  skipped=len(result.skipped), expected_failures=len(result.expectedFailures),
                  unexpected_successes=len(result.unexpectedSuccesses))
    # Failure/skip counts are events; one method can have multiple failed subtests.
    counts["passed"] = result.passed
    counts["accepted"] = counts["tests"] > 0 and counts["passed"] == counts["tests"] and result.wasSuccessful() and not any(counts[k] for k in ("skipped","expected_failures"))
    return counts


def run_module(root, module):
    """A fresh isolated interpreter prevents leakage between test modules."""
    with TemporaryDirectory(prefix="fede-acceptance-") as tmp:
        output=Path(tmp)/"module.json"
        process=subprocess.run([sys.executable,"-I","-B",str(root/"fede_native_acceptance_gate.py"),
                                "--worker",module,"--output",str(output)],cwd=root)
        if not output.is_file():
            return dict(accepted=False,worker_returncode=process.returncode,worker_result_missing=True)
        result=json.loads(output.read_text(encoding="utf-8"))
        if result.get("module")!=module or type(result.get("accepted")) is not bool:
            raise ValueError("Worker result identity mismatch")
        result["worker_returncode"]=process.returncode
        result["accepted"]=result["accepted"] and process.returncode==0
        return result


def run_groups(root, groups=GROUPS, *, expected_head=None, results=None):
    tracked=set(git(root, "ls-files").splitlines())
    for modules in groups.values():
        if not modules or any(m+".py" not in tracked or not (root/(m+".py")).is_file() for m in modules):
            raise ValueError("Required tracked test module missing")
    if results is None:results={}
    for name, modules in groups.items():
        print("\n===", name, "===", flush=True)
        group=dict(modules={}, accepted=False);results[name]=group
        for module in modules:
            if expected_head is not None:verify_checkout(root,expected_head)
            group["modules"][module]=run_module(root,module)
            if expected_head is not None:verify_checkout(root,expected_head)
        group["accepted"]=all(r["accepted"] for r in group["modules"].values())
    return results


def suite_provenance(suite, module):
    """Keep imported tests running, but distinguish them from owned tests."""
    owned, imported = [], []

    def visit(node):
        if isinstance(node, unittest.TestSuite):
            for child in node:
                visit(child)
        else:
            target = owned if type(node).__module__ == module else imported
            target.append(node.id())

    visit(suite)
    return dict(owned_test_ids=owned, imported_test_ids=imported)


def worker(root,module,destination):
    if not module.isidentifier() or not (root/(module+".py")).is_file():
        raise ValueError("Explicit local test module required")
    sys.path.insert(0,str(root))
    loaded=importlib.import_module(module)
    if Path(loaded.__file__).resolve()!=(root/(module+".py")).resolve():
        raise ValueError("Imported test module does not match checkout")
    suite=unittest.TestLoader().loadTestsFromModule(loaded)
    provenance=suite_provenance(suite,module)
    result=unittest.TextTestRunner(verbosity=2,resultclass=GateResult).run(suite)
    report=dict(module=module,**summarize(result),**provenance)
    report["accepted"]=report["accepted"] and bool(provenance["owned_test_ids"])
    publish(destination,report)
    return 0 if report["accepted"] else 1


def publish(destination, report):
    with destination.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected-head")
    p.add_argument("--group", choices=("all",*GROUPS),default="all")
    p.add_argument("--worker",help=argparse.SUPPRESS)
    p.add_argument("--output", type=Path, required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    destination=a.output.resolve()
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        p.error("Use python -I -B")
    if destination.is_relative_to(root) or destination.exists() or not destination.parent.is_dir():
        p.error("Output must be a new file outside the checkout, in an existing directory")
    if a.worker is not None:
        if a.expected_head is not None or a.group!="all":p.error("Worker arguments cannot select a checkout or group")
        return worker(root,a.worker,destination)
    if a.expected_head is None:p.error("--expected-head required")
    verify_checkout(root,a.expected_head)
    selected=GROUPS if a.group=="all" else {a.group:GROUPS[a.group]}
    report=dict(format="fede_native_acceptance_gate/v3", commit=a.expected_head,
                python=platform.python_version(), platform=platform.system(),
                groups={}, requested_group=a.group, selected_groups_passed=False, checkout_clean_after=False, accepted=False,
                source_methodology_certified=False, broker_authenticated=False,
                execution_authorized=False)
    try:
        run_groups(root,selected,expected_head=a.expected_head,results=report["groups"])
        verify_checkout(root,a.expected_head)
        report["checkout_clean_after"]=True
        report["selected_groups_passed"]=all(r["accepted"] for r in report["groups"].values()) and set(report["groups"])==set(selected)
        report["accepted"]=report["selected_groups_passed"] and a.group=="all"
    except (Exception,KeyboardInterrupt) as exc:
        report["gate_error_type"]=type(exc).__name__
        print(f"Acceptance gate interrupted: {exc}", file=sys.stderr)
    publish(destination,report)
    print("Acceptance:", "PASS" if report["accepted"] else
          "SELECTED GROUP PASSED; FULL ACCEPTANCE PENDING" if report["selected_groups_passed"] else "NOT ACCEPTED")
    return 0 if report["selected_groups_passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
