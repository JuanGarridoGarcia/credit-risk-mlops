"""T46.13: the guards of the task that builds the photo (D-214, D-216, D-219), approved by
Juan on 2026-12-12. The clock and the photos are fakes here, and so is the time: they
provoke each failure the build must stop on. The real clock, Prefect and photos are
T46.12 and T46.14."""

import logging
from typing import Any

import pytest

from credit_risk.simulator import build, golden
from credit_risk.simulator.build import BuildError

MINUTE = 60.0


class FakeClock:
    """The clock of the system: each month takes ``minutes`` of the fake time."""

    def __init__(self, at: str | None, time: "FakeTime", minutes: float = 50) -> None:
        self.at, self.time, self.minutes = at, time, minutes
        self.asked: list[tuple[str, float]] = []
        self.fail_at: str | None = None
        self.stuck_at: str | None = None

    def now(self) -> str | None:
        return self.at

    def advance_to(self, month: str, limit: float) -> None:
        self.asked.append((month, limit))
        if month == self.stuck_at:
            self.time.now += limit
            raise BuildError(f"the month {month} did not end within {limit:.0f} s")
        self.time.now += self.minutes * MINUTE
        if month == self.fail_at:
            raise BuildError(f"the run of {month} ended Failed")
        self.at = month


class FakeTime:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class FakePhotos:
    """The photos saved, by name, with the month of the clock when each was taken."""

    def __init__(self, clock: FakeClock, time: FakeTime) -> None:
        self.clock, self.time = clock, time
        self.saved: dict[str, str] = {}
        self.too_full_at: str | None = None
        self.wrong_month = False

    def photograph(self, name: str) -> golden.Manifest:
        self.time.now += 5 * MINUTE
        month = "1999-01" if self.wrong_month else str(self.clock.at)
        self.saved[name] = month
        if name == self.too_full_at:
            raise golden.TooFullError("the databases take more than 70% of their storage")
        return golden.Manifest(name, "c" * 40, month, "2026-12-12T00:00:00Z", 1)

    def whole(self, name: str) -> golden.Manifest:
        if name not in self.saved:
            raise golden.GoldenError(f"the photo {name} has no manifest")
        return golden.Manifest(name, "c" * 40, self.saved[name], "2026-12-12T00:00:00Z", 1)


def _build(clock: FakeClock, photos: FakePhotos, time: FakeTime, **kwargs: Any) -> Any:
    options: dict[str, Any] = {
        "version": "v42", "final": "2014-06", "first": "2014-01", "months": clock,
        "photograph": photos.photograph, "whole": photos.whole, "clock": time,
    } | kwargs  # fmt: skip
    return build.build(**options)


def _world(at: str | None = None, minutes: float = 50) -> tuple[FakeClock, FakePhotos, FakeTime]:
    time = FakeTime()
    clock = FakeClock(at, time, minutes)
    return clock, FakePhotos(clock, time), time


# T46.13
def test_the_build_lives_month_by_month_with_a_checkpoint_each_90_minutes_of_work(
    caplog: pytest.LogCaptureFixture,
) -> None:
    clock, photos, time = _world()
    with caplog.at_level(logging.INFO, logger=build.__name__):
        manifest = _build(clock, photos, time)
    # From T0, one month at a time, each with the limit of a month (D-219).
    months = ["2014-01", "2014-02", "2014-03", "2014-04", "2014-05", "2014-06"]
    assert clock.asked == [(m, 120 * MINUTE) for m in months]
    # 50 minutes a month and 5 a photo: a checkpoint once 90 minutes of work have passed
    # since the last photo, never at the last month, which is the photo itself (D-216).
    assert photos.saved == {"v42/2014-02": "2014-02", "v42/2014-04": "2014-04", "v42": "2014-06"}
    assert (manifest.version, manifest.month) == ("v42", "2014-06")
    lines = [r.getMessage() for r in caplog.records]
    assert lines[0] == "build: starting with 2014-01, building v42 up to 2014-06"
    assert [line for line in lines if " done in " in line] == [
        f"build: month 2014-0{n} done in 3000 s" for n in range(1, 7)
    ]
    assert "build: saving the photo v42/2014-02" in lines
    assert "build: photo v42 of 2014-06 saved in 300 s" in lines


def test_a_build_that_resumes_goes_on_from_the_month_of_its_clock() -> None:
    clock, photos, time = _world(at="2014-03", minutes=100)
    _build(clock, photos, time)
    assert [m for m, _ in clock.asked] == ["2014-04", "2014-05", "2014-06"]
    # 100 minutes a month: a checkpoint after each month but the last.
    assert list(photos.saved) == ["v42/2014-04", "v42/2014-05", "v42"]


@pytest.mark.parametrize("at", ["2014-06", "2014-07", "2018-10"])
def test_a_build_never_starts_with_its_clock_at_or_past_the_last_month(at: str) -> None:
    clock, photos, time = _world(at=at)
    with pytest.raises(BuildError, match="nothing to build"):
        _build(clock, photos, time)
    assert clock.asked == []
    assert photos.saved == {}


def test_a_month_that_does_not_end_in_its_limit_stops_the_build_and_nothing_is_saved() -> None:
    clock, photos, time = _world()
    clock.stuck_at = "2014-02"
    with pytest.raises(BuildError, match="did not end within 7200 s"):
        _build(clock, photos, time, month_limit=120 * MINUTE)
    assert [m for m, _ in clock.asked] == ["2014-01", "2014-02"]
    assert photos.saved == {}


def test_a_month_that_fails_stops_the_build_without_a_photo() -> None:
    clock, photos, time = _world()
    clock.fail_at = "2014-03"
    with pytest.raises(BuildError, match="ended Failed"):
        _build(clock, photos, time)
    assert "v42" not in photos.saved
    assert clock.asked[-1][0] == "2014-03"


def test_a_month_the_clock_did_not_reach_stops_the_build() -> None:
    clock, photos, time = _world()
    original = clock.advance_to

    def lagging(month: str, limit: float) -> None:
        original(month, limit)
        if month == "2014-02":
            clock.at = "2014-01"

    clock.advance_to = lagging  # type: ignore[method-assign]
    lag = "the month 2014-02 did not complete: the clock is at 2014-01"
    with pytest.raises(BuildError, match=lag):
        _build(clock, photos, time)
    assert photos.saved == {}


def test_a_photo_that_fills_too_much_or_holds_another_month_stops_the_build() -> None:
    clock, photos, time = _world()
    photos.too_full_at = "v42/2014-02"
    with pytest.raises(golden.TooFullError):
        _build(clock, photos, time)
    assert [m for m, _ in clock.asked] == ["2014-01", "2014-02"]
    clock, photos, time = _world()
    photos.wrong_month = True
    with pytest.raises(BuildError, match="holds 1999-01, not 2014-02"):
        _build(clock, photos, time)


def test_the_build_ends_well_only_with_its_photo_whole_and_of_the_last_month() -> None:
    clock, photos, time = _world()
    photos.whole = lambda name: golden.Manifest(name, "c", "2014-05", "x", 1)  # type: ignore[method-assign]
    with pytest.raises(BuildError, match="reaches 2014-05, not 2014-06"):
        _build(clock, photos, time)

    def missing(name: str) -> golden.Manifest:
        raise golden.GoldenError(f"the photo {name} lacks 1 files")

    clock, photos, time = _world()
    photos.whole = missing  # type: ignore[method-assign]
    with pytest.raises(golden.GoldenError, match="lacks 1 files"):
        _build(clock, photos, time)


@pytest.mark.parametrize("version", ["v42/2014-02", "42", "v42-1", ""])
def test_a_build_is_named_as_the_photo_of_a_run(version: str) -> None:
    clock, photos, time = _world()
    with pytest.raises(BuildError, match="not the name of a photo"):
        _build(clock, photos, time, version=version)
    assert clock.asked == []


def test_the_months_follow_one_another_across_years() -> None:
    assert build.next_month("2014-12") == "2015-01"
    assert build.next_month("2016-01") == "2016-02"
    assert build.next_month("2018-09") == "2018-10"


@pytest.mark.parametrize(
    ("raised", "code"),
    [
        (None, 0),
        (BuildError("the month 2016-03 did not end within 7200 s"), 1),
        (golden.GoldenError("the photo v42 lacks 1 files"), 1),
        (golden.TooFullError("more than 70%"), golden.TOO_FULL),
    ],
)
def test_every_failure_of_the_build_ends_its_task_with_an_error_code(
    monkeypatch: pytest.MonkeyPatch, raised: Exception | None, code: int
) -> None:
    """What the workflow sees of the task is its exit code: only a whole photo is 0."""

    def fake_build(**kwargs: Any) -> golden.Manifest:
        if raised is not None:
            raise raised
        return golden.Manifest("v42", "c", "2018-10", "x", 1)

    monkeypatch.setattr(build, "build", fake_build)
    monkeypatch.setattr(golden, "_client", lambda: object())
    monkeypatch.setattr(golden, "data_bucket", lambda: "credit-risk-data-123456789012")
    monkeypatch.setattr("credit_risk.flows.wait_for_prefect", lambda: None)
    assert build.main(["--version", "v42", "--final", "2018-10"]) == code
