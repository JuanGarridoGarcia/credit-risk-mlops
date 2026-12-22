"""T22.2: the rules of continuous delivery, read from the workflows (D-130 to D-136).

What only runs on main cannot run in a pull request; these checks keep its rules from
being lost by an edit of the YAML.
"""

import os
import re
import subprocess
import tomllib
from pathlib import Path
from typing import Any

import yaml
from ci.tags import IMAGES, plan

from credit_risk import __version__

WORKFLOWS = Path(__file__).parents[2] / ".github" / "workflows"
PINNED = re.compile(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}")


def _load(name: str) -> dict[str, Any]:
    loaded: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text())
    # YAML 1.1 reads the key "on" as True.
    loaded["on"] = loaded.pop(True, loaded.get("on"))
    workflow: dict[str, Any] = loaded
    return workflow


def _steps(job: dict[str, Any]) -> list[dict[str, Any]]:
    steps: list[dict[str, Any]] = job["steps"]
    return steps


def _index(steps: list[dict[str, Any]], text: str) -> int:
    found = [i for i, s in enumerate(steps) if text in str(s.get("name", "")) + s.get("run", "")]
    assert len(found) == 1, f"one step with {text!r}: {found}"
    return found[0]


CHECKS = {
    "quality",
    "tests",
    "secrets",
    "image",
    "integration",
    "coverage",
    "e2e",
    "reproducibility",
}


# T22.2
def test_publish_runs_only_on_main_and_releases_after_the_eight_jobs() -> None:
    ci = _load("ci.yml")
    assert ci["on"]["push"] == {"branches": ["main"], "tags": ["v*"]}
    assert "pull_request" in ci["on"]
    publish = ci["jobs"]["publish"]
    assert set(publish["needs"]) == CHECKS
    assert set(ci["jobs"]) == CHECKS | {"publish"}
    condition = publish["if"]
    assert "github.event_name == 'push'" in condition
    assert "github.ref == 'refs/heads/main'" in condition
    assert "startsWith(github.ref, 'refs/tags/v')" in condition
    # Cancelling is for pull requests only: a publication is never cut halfway.
    assert ci["concurrency"]["cancel-in-progress"] == "${{ github.event_name == 'pull_request' }}"


def test_only_publish_can_write_packages() -> None:
    for name in ("ci.yml", "security.yml"):
        workflow = _load(name)
        assert workflow["permissions"] == {"contents": "read"}, name
        for job_name, job in workflow["jobs"].items():
            permissions = job.get("permissions", {})
            if (name, job_name) == ("ci.yml", "publish"):
                assert permissions == {"contents": "read", "packages": "write"}
            else:
                assert permissions.get("packages") in (None, "read"), (name, job_name)
                assert set(permissions.values()) <= {"read"}, (name, job_name)


def test_publish_builds_nothing_and_goes_scan_push_smoke_promote() -> None:
    jobs = _load("ci.yml")["jobs"]
    integration, publish = _steps(jobs["integration"]), _steps(jobs["publish"])
    # The images travel from the job that tested them (D-133).
    keep = _index(integration, "docker save credit-risk:serve credit-risk:train")
    upload = _index(integration, "Upload the tested images")
    assert keep < upload
    assert integration[upload]["with"]["name"] == "tested-images"
    assert all("build-push-action" not in s.get("uses", "") for s in publish)
    assert all("docker build" not in s.get("run", "") for s in publish)
    download = _index(publish, "Download the images the integration job tested")
    assert publish[download]["with"]["name"] == "tested-images"
    # Trivy blocks on HIGH and CRITICAL (D-135) before anything is pushed, with the same
    # gate as every pull request (ci/scan.sh, T22.2, E-134).
    trivy = _index(publish, "Trivy")
    assert publish[trivy]["run"].strip() == "sh ci/scan.sh"
    release = _index(publish, "Pull the images the commit published from main")
    push = _index(publish, "python -m ci.publish")
    assert download < trivy
    assert release < trivy < push
    assert push == len(publish) - 1
    # Push, smoke test and promotion are one step, in that order (ci/publish.py, T22.4).
    assert "--fresh-pull" in publish[push]["run"]


def test_every_action_is_pinned_by_its_commit() -> None:
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for job in _load(path.name)["jobs"].values():
            # A job that calls a workflow calls one of this repository, at this commit.
            if "uses" in job:
                assert job["uses"].startswith("./.github/workflows/"), (path.name, job["uses"])
                continue
            for step in _steps(job):
                if "uses" in step:
                    assert PINNED.fullmatch(step["uses"]), (path.name, step["uses"])


def test_the_weekly_scan_reads_the_published_main_images() -> None:
    image = _load("security.yml")["jobs"]["image"]
    assert image["strategy"]["matrix"]["target"] == ["serve", "train", "grafana"]
    run = plan("refs/heads/main", "0" * 40, __version__, "JuanGarridoGarcia/credit-risk-mlops")
    expected = run.repositories["serve"].replace("serve", "${{ matrix.target }}") + ":main"
    assert image["env"]["IMAGE"] == expected
    steps = _steps(image)
    assert all("build-push-action" not in s.get("uses", "") for s in steps)
    assert '"$IMAGE"' in steps[_index(steps, "Trivy")]["run"]


def _runs(steps: list[dict[str, Any]]) -> str:
    return "\n".join(str(s.get("run", "")) for s in steps)


# T37.1
def test_each_unit_run_has_one_place_and_the_coverage_minimums_stay() -> None:
    jobs = _load("ci.yml")["jobs"]
    makefile = (WORKFLOWS.parents[1] / "Makefile").read_text()
    recipes = dict(re.findall(r"^([\w-]+):[^\n]*\n((?:\t[^\n]*\n?)*)", makefile, re.M))
    # integration runs only the integration tests and hands its coverage over (D-174).
    integration = _steps(jobs["integration"])
    assert "make test-integration" in _runs(integration)
    assert "docker run --rm credit-risk:test" not in _runs(integration)
    assert "tests/unit" not in recipes["test-integration"]
    upload = integration[_index(integration, "Keep the integration coverage")]
    assert upload["with"]["name"] == "coverage-integration"
    assert upload["with"]["path"] == ".coverage.integration"
    # tests runs the unit tests once and hands its coverage over.
    tests = _steps(jobs["tests"])
    assert "make test" in _runs(tests).split("\n")
    upload = tests[_index(tests, "Keep the unit coverage")]
    assert upload["with"]["name"] == "coverage-unit"
    assert upload["with"]["path"] == ".coverage.unit"
    # image runs the unit tests inside the image, against the installed package.
    image = _steps(jobs["image"])
    built = image[_index(image, "Build the test image")]
    assert built["with"]["target"] == "test"
    assert "docker run --rm credit-risk:test" in _runs(image)
    # coverage joins both and applies the two minimums of D-064.
    coverage = jobs["coverage"]
    assert set(coverage["needs"]) == {"tests", "integration"}
    steps = _steps(coverage)
    download = steps[_index(steps, "Download the coverage")]
    assert download["with"] == {"pattern": "coverage-*", "merge-multiple": True}
    assert _index(steps, "make coverage") < _index(steps, "make diff-cover")
    assert "coverage combine --keep .coverage.unit .coverage.integration" in recipes["coverage"]
    assert "coverage report" in recipes["coverage"]
    assert "--fail-under=0" not in recipes["coverage"]
    assert "--fail-under=90" in recipes["diff-cover"]
    pyproject = (WORKFLOWS.parents[1] / "pyproject.toml").read_text()
    assert re.search(r"^fail_under = 85$", pyproject, re.M)


def _recipe(target: str) -> str:
    makefile = (WORKFLOWS.parents[1] / "Makefile").read_text()
    return makefile.split(f"\n{target}:")[1].split("\n\n")[0]


# T39.1
def test_the_infra_check_runs_on_every_pull_request_and_blocks_on_every_finding() -> None:
    infra = _load("infra.yml")
    # Required by the ruleset: it runs on every pull request, with no path filter (E-025).
    assert infra["on"]["pull_request"] is None
    assert infra["on"]["push"] == {"branches": ["main"]}
    assert set(infra["jobs"]) == {"infra"}
    assert infra["jobs"]["infra"]["name"].startswith("infra")
    assert "make infra-check" in _runs(_steps(infra["jobs"]["infra"])).split("\n")
    recipe = _recipe("infra-check")
    for step in (
        "fmt -check -recursive",
        "validate",
        "$(TFLINT) --init",
        "config --severity HIGH,CRITICAL --exit-code 1",
        "$(TERRAFORM) test",
    ):
        assert step in recipe, step
    assert "-backend=false" in recipe  # no AWS: init never reaches the state


#: The jobs that may ask GitHub for a token for AWS, and all they may ask for. The drift
#: check takes the read-only role (T39.4); those of the system take the apply role, which
#: trusts only main (D-181, T43.6); the single measurement takes the read-only role too
#: (D-315). A job that calls aws-session grants it its own.
AWS_JOBS = {
    ("infra-drift.yml", "drift"): {"contents": "read", "id-token": "write"},
    ("aws-up.yml", "up"): {
        "contents": "read", "id-token": "write", "actions": "read", "issues": "write",
    },
    ("aws-session.yml", "session"): {
        "contents": "read", "id-token": "write", "actions": "read", "issues": "write",
    },
    ("aws-golden.yml", "check"): {"contents": "read", "id-token": "write"},
    ("aws-golden.yml", "start"): {
        "contents": "read", "id-token": "write", "actions": "read", "issues": "write",
    },
    # The watches only read ECS and the logs of the build (T46.18).
    **{("aws-golden.yml", f"watch-{n}"): {"contents": "read", "id-token": "write"}
       for n in range(1, 5)},
    ("aws-golden.yml", "end"): {"contents": "read", "id-token": "write", "issues": "write"},
    ("aws-golden.yml", "promote"): {"contents": "read", "id-token": "write", "issues": "write"},
    ("aws-down.yml", "down"): {"contents": "read", "id-token": "write", "issues": "write"},
    ("aws-ttl.yml", "ttl"): {"contents": "read", "id-token": "write", "issues": "write"},
    ("aws-data.yml", "data"): {"contents": "read", "id-token": "write", "issues": "write"},
    # Read-only role (D-315, T67.2): counts its own runs that ended well (T67.1), and opens
    # an issue when the photo's decisions differ from the rehearsal's (D-316, T68.4).
    ("business-value.yml", "measure"): {
        "contents": "read", "id-token": "write", "actions": "read", "issues": "write",
    },
    # Read-only role (D-245, T67.2): reads the photo to make the file of the public demo.
    ("demo-file.yml", "export"): {"contents": "read", "id-token": "write"},
}  # fmt: skip
#: The only job outside AWS that asks for a token: GitHub Pages takes it to publish the demo
#: site (D-253). It reaches no role of AWS.
PAGES_JOBS = {
    ("site.yml", "deploy"): {"contents": "read", "pages": "write", "id-token": "write"},
}


# T39.3
def test_only_the_drift_check_and_the_workflows_of_the_system_ask_for_a_token_for_aws() -> None:
    found = set()
    for path in sorted(WORKFLOWS.glob("*.yml")):
        workflow = _load(path.name)
        assert "id-token" not in workflow.get("permissions", {}), path.name
        for job_name, job in workflow["jobs"].items():
            permissions = job.get("permissions", {})
            if (path.name, job_name) in AWS_JOBS | PAGES_JOBS:
                expected = (AWS_JOBS | PAGES_JOBS)[(path.name, job_name)]
                assert permissions == expected, (path.name, job_name)
                found.add((path.name, job_name))
            else:
                assert "id-token" not in permissions, (path.name, job_name)
    assert found == set(AWS_JOBS) | set(PAGES_JOBS)
    # The job of Pages: only main, never a pull request, and nothing of AWS in it.
    for name, job_name in PAGES_JOBS:
        job = _load(name)["jobs"][job_name]
        assert job["if"] == "github.event_name != 'pull_request' && github.ref == 'refs/heads/main'"
        text = yaml.safe_dump(job)
        for word in ("aws", "AWS_ROLE", "role-to-assume"):
            assert word not in text, (name, job_name, word)
    # Those of the system never run for a pull request, and only from main.
    for name, job_name in AWS_JOBS:
        if name == "infra-drift.yml":
            continue
        workflow = _load(name)
        assert "pull_request" not in (workflow["on"] or {}), name
        assert "github.ref == 'refs/heads/main'" in workflow["jobs"][job_name]["if"], name


def test_no_workflow_holds_a_key_of_aws() -> None:
    for path in sorted(WORKFLOWS.glob("*.yml")):
        text = path.read_text()
        for key in (
            "AWS_ACCESS_KEY_ID",
            "AWS_SECRET_ACCESS_KEY",
            "AWS_SESSION_TOKEN",
            "secrets.AWS",
        ):
            assert key not in text, (path.name, key)


# T39.4
def test_the_drift_check_plans_read_only_and_fails_on_any_change() -> None:
    drift = _load("infra-drift.yml")
    assert "schedule" in drift["on"]
    assert "workflow_dispatch" in drift["on"]
    assert "infra/**" in drift["on"]["pull_request"]["paths"]
    assert "make infra-drift" in _runs(_steps(drift["jobs"]["drift"]))
    recipe = _recipe("infra-drift")
    # The read-only role, and a plan that never takes the lock and fails on any change.
    assert "role/credit-risk-bootstrap/credit-risk-github-plan" in recipe
    assert "credit-risk-github-apply" not in recipe
    assert "plan -input=false -lock=false -detailed-exitcode" in recipe


# T41.2
def test_the_grafana_image_is_built_tested_scanned_and_published_with_the_others() -> None:
    assert IMAGES == ("serve", "train", "grafana")
    ci = _load("ci.yml")["jobs"]
    integration = _steps(ci["integration"])
    build = integration[_index(integration, "Build the grafana image")]
    assert build["with"]["context"] == "grafana"
    assert build["with"]["tags"] == "credit-risk:grafana"
    # Built before the integration tests run against it, then kept as tested.
    assert _index(integration, "Build the grafana image") < _index(
        integration, "make test-integration"
    )
    keep = integration[_index(integration, "Keep the tested images")]["run"]
    assert '"grafana": "%s"' in keep
    assert "credit-risk:grafana" in keep.split("docker save")[1]
    publish = _steps(ci["publish"])
    assert publish[_index(publish, "Trivy")]["run"].strip() == "sh ci/scan.sh"
    trivy = (ROOT / "ci" / "scan.sh").read_text()
    assert "for image in serve train grafana; do" in trivy
    assert "--exit-code 1" in trivy
    pull = publish[_index(publish, "Pull the images the commit published")]["run"]
    assert "for image in serve train grafana; do" in pull


ROOT = Path(__file__).parents[2]
UV_IMAGE = re.compile(r"^FROM astral/uv:(\d+\.\d+\.\d+)@sha256:[0-9a-f]{64} AS uv$", re.M)
UV_BUILD = re.compile(r"^uv_build>=(\d+)\.(\d+)\.(\d+),<(\d+)\.(\d+)$")
OTHER_UV_INSTALL = re.compile(r"pip install[^\n]*\buv\b|astral\.sh/uv|install-uv")


def _uv_versions(pyproject: str, dockerfile: str) -> list[str]:
    """Every version of uv the repository names; [] means they all agree (D-221)."""
    found: list[str] = []
    project = tomllib.loads(pyproject)
    required = project.get("tool", {}).get("uv", {}).get("required-version", "")
    exact = re.fullmatch(r"==(\d+\.\d+\.\d+)", required)
    if not exact:
        return [f"required-version is not an exact pin: {required!r}"]
    version = exact.group(1)
    images = UV_IMAGE.findall(dockerfile)
    if images != [version]:
        found.append(f"astral/uv of the Dockerfile {images} is not {version}")
    major, minor, _ = version.split(".")
    builds = [r for r in project["build-system"]["requires"] if r.startswith("uv_build")]
    bounds = [UV_BUILD.fullmatch(r) for r in builds]
    expected = (*version.split("."), major, str(int(minor) + 1))
    if len(bounds) != 1 or bounds[0] is None or bounds[0].groups() != expected:
        found.append(f"uv_build {builds} is not >={version},<{major}.{int(minor) + 1}")
    return found


def _uv_in_workflow(name: str, workflow: dict[str, Any], text: str) -> list[str]:
    """What in one workflow could install a uv other than the one of pyproject.toml."""
    found = [f"{name}: UV_VERSION"] if "UV_VERSION" in text else []
    if OTHER_UV_INSTALL.search(text):
        found.append(f"{name}: installs uv without setup-uv")
    for job_name, job in workflow["jobs"].items():
        checked_out = False
        for step in job.get("steps", []):
            uses = step.get("uses", "")
            checked_out = checked_out or uses.startswith("actions/checkout@")
            if uses.startswith("astral-sh/setup-uv@"):
                with_ = step.get("with", {})
                if "version" in with_ or "version-file" in with_:
                    found.append(f"{name}/{job_name}: setup-uv is given a version")
                if "working-directory" in with_:
                    found.append(f"{name}/{job_name}: setup-uv reads another directory")
                # Without the checkout there is no pyproject.toml, and setup-uv installs
                # the latest uv without a word.
                if not checked_out:
                    found.append(f"{name}/{job_name}: setup-uv before the checkout")
    return found


# T37.2
def test_the_version_of_uv_is_one() -> None:
    found = _uv_versions((ROOT / "pyproject.toml").read_text(), (ROOT / "Dockerfile").read_text())
    for path in sorted(WORKFLOWS.glob("*.yml")):
        found += _uv_in_workflow(path.name, _load(path.name), path.read_text())
    assert found == []


# T37.2
def test_a_second_version_of_uv_is_caught() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text()
    dockerfile = (ROOT / "Dockerfile").read_text()
    pin = re.search(r'required-version = "==([\d.]+)"', pyproject)
    assert pin
    version = pin.group(1)
    assert _uv_versions(pyproject.replace(f"=={version}", f">={version}"), dockerfile)
    assert _uv_versions(pyproject, dockerfile.replace(f"astral/uv:{version}", "astral/uv:0.0.1"))
    assert _uv_versions(pyproject.replace(f"uv_build>={version}", "uv_build>=0.0.1"), dockerfile)
    good = {
        "jobs": {"j": {"steps": [{"uses": "actions/checkout@x"}, {"uses": "astral-sh/setup-uv@y"}]}}
    }
    assert _uv_in_workflow("w", good, "") == []
    assert _uv_in_workflow("w", good, "env:\n  UV_VERSION: '1'")
    assert _uv_in_workflow("w", good, "run: pip install uv")
    given = {
        "jobs": {
            "j": {
                "steps": [
                    {"uses": "actions/checkout@x"},
                    {"uses": "astral-sh/setup-uv@y", "with": {"version": "1"}},
                ]
            }
        }
    }
    assert _uv_in_workflow("w", given, "")
    early = {
        "jobs": {"j": {"steps": [{"uses": "astral-sh/setup-uv@y"}, {"uses": "actions/checkout@x"}]}}
    }
    assert _uv_in_workflow("w", early, "")


# T22.2
def test_the_gate_of_trivy_runs_on_every_pull_request_after_the_images_are_built() -> None:
    """E-134: the pull requests were green while the same images failed the gate on main."""
    ci = _load("ci.yml")
    assert "pull_request" in ci["on"]
    integration = _steps(ci["jobs"]["integration"])
    assert "if" not in ci["jobs"]["integration"]  # the job runs on every pull request
    trivy = _index(integration, "Trivy")
    assert "if" not in integration[trivy]  # and so does its gate
    assert integration[trivy]["run"].strip() == "sh ci/scan.sh"
    for image in IMAGES:
        assert _index(integration, f"Build the {image} image") < trivy


#: A stand-in for docker: records its arguments, one call per line, and fails for the
#: image named in FAIL_IMAGE (as Trivy does with --exit-code 1 on a finding).
FAKE_DOCKER = """#!/bin/sh
echo "$*" >> "$CALLS"
[ -n "$FAIL_IMAGE" ] && case "$*" in *"credit-risk:$FAIL_IMAGE"*) exit 1 ;; esac
exit 0
"""


def _scan(tmp_path: Path, fail: str) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    bin_ = tmp_path / "bin"
    bin_.mkdir(exist_ok=True)
    docker = bin_ / "docker"
    docker.write_text(FAKE_DOCKER)
    docker.chmod(0o755)
    calls = tmp_path / f"calls-{fail or 'none'}"
    env = {**os.environ, "PATH": f"{bin_}:{os.environ['PATH']}", "CALLS": str(calls),
           "FAIL_IMAGE": fail}  # fmt: skip
    run = subprocess.run(
        ["sh", str(ROOT / "ci" / "scan.sh")], cwd=ROOT, env=env, capture_output=True,
        text=True, check=False,
    )  # fmt: skip
    return run, calls.read_text().splitlines() if calls.exists() else []


# T22.2
def test_the_scan_checks_every_image_before_it_fails(tmp_path: Path) -> None:
    """E-134: the old loop stopped at the first image, hiding the findings of the others."""
    run, calls = _scan(tmp_path, fail="serve")  # the first image fails
    assert run.returncode == 1
    assert [c.split()[-1] for c in calls] == [f"credit-risk:{i}" for i in IMAGES]
    assert "Trivy blocks: serve" in run.stdout
    for call in calls:
        # A finding with no fixed version anywhere does not block (E-146, D-265)...
        assert "--severity HIGH,CRITICAL --ignore-unfixed --exit-code 1" in call
        assert "--ignorefile /work/.trivyignore.yaml" in call
    # ...and stays visible: the weekly scan shows it, with the same pinned Trivy.
    weekly = _runs(_steps(_load("security.yml")["jobs"]["image"]))
    assert "--severity HIGH,CRITICAL" in weekly
    assert "--ignore-unfixed" not in weekly
    pinned = re.search(r"aquasec/trivy:\S+@sha256:[0-9a-f]{64}", calls[0])
    assert pinned is not None
    assert pinned.group(0) in weekly
    # Nothing to block: every image scanned, and the gate passes.
    run, calls = _scan(tmp_path, fail="")
    assert run.returncode == 0, run.stdout
    assert len(calls) == len(IMAGES)
