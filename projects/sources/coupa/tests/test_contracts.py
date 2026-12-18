"""Offline checks. Managed streaming behaviour needs a workspace smoke test."""

import ast
import re
import sqlite3
from pathlib import Path

import yaml
from sdp_utils.currency import normalize_currency
from sdp_utils.quality import required

PROJECT = Path(__file__).resolve().parents[1]


def test_bundle_owns_disjoint_source_trees():
    config = yaml.safe_load((PROJECT / "databricks.yml").read_text())
    resources = [
        p for p in PROJECT.glob(config["include"][0]) if ".pipeline." in p.name
    ]
    domains = {"suppliers", "procurement", "payables", "finance", "gold"}
    assert len(resources) == len(domains)
    for path in resources:
        pipelines = yaml.safe_load(path.read_text())["resources"]["pipelines"]
        (key,) = pipelines
        domains.remove(key)
        pipeline = pipelines[key]
        assert pipeline["libraries"] == [{"glob": {"include": f"../src/{key}/**"}}]
        assert (path.parent / pipeline["root_path"]).resolve() == PROJECT / "src" / key
        assert (PROJECT / "src" / key / "definitions.py").is_file()
        assert pipeline["environment"]["dependencies"] == [
            "../dist/sdp_utils-0.2.0-*.whl"
        ]
        assert pipeline["serverless"] and not pipeline["continuous"]


def test_registration_files_are_independent():
    for path in PROJECT.glob("src/**/*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                assert node.module.split(".")[0] in {"pyspark", "sdp_utils"}
            if isinstance(node, ast.Attribute):
                assert node.attr not in {"collect", "write", "writeStream", "set"}
            if isinstance(node, ast.Name):
                assert node.id != "__file__"


def test_worker_function():
    assert normalize_currency(" aud ") == "AUD"
    assert normalize_currency(None) is None


def test_publication_waits_for_finance():
    resource = yaml.safe_load((PROJECT / "resources/publication.job.yml").read_text())
    job = resource["resources"]["jobs"]["publication"]
    assert job["max_concurrent_runs"] == 1
    expected = {
        "suppliers": set(),
        "payables": set(),
        "procurement": set(),
        "finance": {"suppliers", "procurement", "payables"},
        "gold": {"finance"},
    }
    assert {t["task_key"] for t in job["tasks"]} == set(expected)
    for task in job["tasks"]:
        name = task["task_key"]
        assert task["pipeline_task"]["pipeline_id"] == (
            "${resources.pipelines." + name + ".id}"
        )
        assert not task["pipeline_task"]["full_refresh"]
        assert {x["task_key"] for x in task.get("depends_on", [])} == expected[name]
        if expected[name]:
            assert task["run_if"] == "ALL_SUCCESS"


def test_only_limit_discrepancies_qualify_for_a_waiver():
    tree = ast.parse((PROJECT / "src/payables/definitions.py").read_text())
    rules = ast.literal_eval(
        next(n.value for n in tree.body if isinstance(n, ast.Assign))
    )
    with sqlite3.connect(":memory:") as db:
        db.create_function(
            "regexp", 2, lambda pattern, x: bool(x and re.fullmatch(pattern, x))
        )
        for amount, order_id, failures in [
            (50, 10, set()),
            (None, 10, {"invalid_amount"}),
            (-1, 10, {"invalid_amount"}),
            (120, 10, {"over_limit"}),
            (120, None, {"over_limit", "missing_key"}),
        ]:
            actual = set()
            for name, predicate in rules.items():
                check = required(predicate.replace("RLIKE", "REGEXP"))
                result = db.execute(
                    f"SELECT {check} FROM (SELECT 1 invoice_id, 1 invoice_version, "
                    "? order_id, 1 supplier_id, 'AUD' currency, ? amount, "
                    "100 approved_limit)",
                    (order_id, amount),
                ).fetchone()[0]
                if not result:
                    actual.add(name)
            assert actual == failures


def test_development_gate_fails_fast():
    bundle = yaml.safe_load((PROJECT / "databricks.yml").read_text())
    dev = bundle["targets"]["dev"]
    config = dev["resources"]["pipelines"]["finance"]["configuration"]
    assert config["pipelines.numUpdateRetryAttempts"] == "0"
    assert config["pipelines.maxFlowRetryAttempts"] == "0"
