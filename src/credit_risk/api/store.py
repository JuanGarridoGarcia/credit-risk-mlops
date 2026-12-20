"""What the API writes to Postgres: ``serving.requests``, ``serving.predictions`` and
``serving.purchases``.

A prediction is written before it is answered, in the same transaction as its request
(D-121): if the database cannot take it, the client gets a 503 and no prediction. A
batch is one transaction. A loan already scored by the same pair of models is not
stored again (D-114): the stored prediction is read back and answered instead.

A purchase is judged by :func:`credit_risk.api.purchases.judge` on what is stored, in the
request's transaction, under a lock on the client's order and on the client's share of
the loan, so two requests at once cannot both create the same order or overfill a loan.
"""

import json
import logging
import time
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Final, Protocol

from psycopg import Connection
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

from credit_risk import alerts
from credit_risk.api.demo import First
from credit_risk.api.purchases import Order, Outcome, Prediction, Stored, judge
from credit_risk.api.scoring import Scored

log = logging.getLogger(__name__)

#: Seconds before a month with no threshold at all is looked at again (D-225): a batch of
#: a thousand loans of such a month asks once, and thresholds written later are seen.
LOOK_AGAIN: Final = 60.0

#: Columns of ``serving.predictions`` read back for an answer, in this order.
ANSWER: Final = (
    "prediction_id", "loan_id", "listed", "covered", "pd", "lgd", "ead", "expected_loss", "el_rate",
    "expected_return", "minimum", "passes", "reasons", "pd_version", "lgd_version",
    "rule_version", "api_version",
)  # fmt: skip


@dataclass
class RequestRow:
    """One row of ``serving.requests`` (D-115)."""

    request_id: uuid.UUID
    endpoint: str
    api_version: str
    status: int = 200
    latency_ms: float = 0.0
    client: str | None = None
    loans: int = 0
    rejected: int = 0
    versions: dict[str, str | None] | None = None
    body: Any = None
    errors: Any = None


@dataclass(frozen=True)
class Answer:
    """A stored prediction as the API answers it; ``stored_earlier`` for a repeat."""

    values: dict[str, Any]
    stored_earlier: bool


def _json(value: Any) -> Jsonb | None:
    return None if value is None else Jsonb(value, dumps=lambda v: json.dumps(v, default=str))


def _insert_request(conn: Connection[Any], row: RequestRow) -> None:
    versions = row.versions or {}
    conn.execute(
        """
        INSERT INTO serving.requests (request_id, endpoint, client, status, latency_ms,
            loans, rejected, pd_version, lgd_version, rule_version, api_version, body, errors)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            row.request_id, row.endpoint, row.client, row.status, row.latency_ms, row.loans,
            row.rejected, versions.get("pd"), versions.get("lgd"), versions.get("buy_rule"),
            row.api_version, _json(row.body), _json(row.errors),
        ),
    )  # fmt: skip


def _values(s: Scored, row: RequestRow) -> tuple[Any, ...]:
    v = row.versions or {}
    return (
        row.request_id, s.loan_id, s.listed, v.get("pd"), v.get("lgd"), v.get("buy_rule"),
        row.api_version, s.covered, s.pd, s.lgd, s.ead, s.expected_loss, s.el_rate,
        s.expected_return, s.minimum, s.passes, s.base_value, _json(s.contributions),
        _json(s.reasons), _json(s.features), _json(s.request),
    )  # fmt: skip


INSERT_PREDICTION: Final = """
    INSERT INTO serving.predictions (request_id, loan_id, listed, pd_version, lgd_version,
        rule_version, api_version, covered, pd, lgd, ead, expected_loss, el_rate,
        expected_return, minimum, passes, base_value, contributions, reasons, features,
        request)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT ON CONSTRAINT predictions_once DO NOTHING
"""


#: Turns the outcomes of a request's purchases into its results and its request row.
Describe = Callable[[list[Outcome]], None]


class Saver(Protocol):
    """What the application needs from a store; tests use one in memory."""

    def open(self) -> None: ...

    def close(self) -> None: ...

    def alive(self) -> bool: ...

    def save(self, row: RequestRow, scored: Sequence[Scored]) -> list[Answer]: ...

    def record(self, row: RequestRow) -> bool: ...

    def threshold(
        self, month: date, pd_version: str, lgd_version: str, rule_version: str
    ) -> float | None: ...

    def missing(
        self, month: date, pd_version: str, lgd_version: str, rule_version: str
    ) -> None: ...

    def purchase(
        self, row: RequestRow, orders: Sequence[Order], describe: Describe
    ) -> list[Outcome]: ...

    def first(self, loan_id: int) -> First | None: ...


class Store:
    """A small pool of connections to the project's Postgres."""

    def __init__(self, conninfo: str, size: int = 10) -> None:
        self.pool: ConnectionPool[Connection[Any]] = ConnectionPool(
            conninfo, min_size=1, max_size=size, open=False, timeout=5.0,
            kwargs={"connect_timeout": 3},
        )  # fmt: skip
        # Thresholds found are kept: a row of serving.thresholds never changes (D-312).
        self._thresholds: dict[tuple[date, str, str, str], float] = {}
        # The pairs already alerted for a month with no threshold of theirs (D-225), and
        # when a month with no threshold at all was last looked at.
        self._missing: set[tuple[date, str, str, str]] = set()
        self._looked: dict[tuple[date, str, str, str], float] = {}

    def open(self) -> None:
        self.pool.open(wait=False)

    def close(self) -> None:
        self.pool.close()

    def alive(self) -> bool:
        """Whether a query reaches the database now."""
        try:
            with self.pool.connection(timeout=2.0) as conn:
                conn.execute("SELECT 1")
            return True
        except Exception:  # noqa: BLE001 - any failure means "not now"
            return False

    def save(self, row: RequestRow, scored: Sequence[Scored]) -> list[Answer]:
        """Write the request and its predictions in one transaction; answer each loan.

        Loans already stored for this pair of models are not written again: their stored
        prediction is the answer (D-114).
        """
        with self.pool.connection() as conn, conn.transaction():
            _insert_request(conn, row)
            new: set[int] = set()
            with conn.cursor() as cur:
                for s in scored:
                    cur.execute(INSERT_PREDICTION, _values(s, row))
                    if cur.rowcount == 1:
                        new.add(s.loan_id)
            v = row.versions or {}
            stored = _read(conn, [s.loan_id for s in scored], v.get("pd"), v.get("lgd"))
        return [Answer(stored[s.loan_id], s.loan_id not in new) for s in scored]

    def purchase(
        self, row: RequestRow, orders: Sequence[Order], describe: Describe
    ) -> list[Outcome]:
        """Judge and write ``orders`` of the client ``row.client`` in one transaction.

        ``describe`` turns the outcomes into what the request row keeps (counts, and the
        body and errors of refused purchases), written in the same transaction.
        """
        client = str(row.client)
        with self.pool.connection() as conn, conn.transaction():
            _insert_request(conn, row)
            outcomes = [_purchase(conn, row, client, order) for order in orders]
            describe(outcomes)
            conn.execute(
                "UPDATE serving.requests SET loans = %s, rejected = %s, body = %s,"
                " errors = %s WHERE request_id = %s",
                (row.loans, row.rejected, _json(row.body), _json(row.errors), row.request_id),
            )
        return outcomes

    def threshold(
        self, month: date, pd_version: str, lgd_version: str, rule_version: str
    ) -> float | None:
        """The threshold of the model for loans listed in ``month`` under this pair and rule
        (D-304, D-312), or None while the flow has not computed it."""
        key = (month, pd_version, lgd_version, rule_version)
        if key in self._thresholds:
            return self._thresholds[key]
        with self.pool.connection() as conn:
            found = conn.execute(
                "SELECT threshold FROM serving.thresholds WHERE month = %s AND investor = 'model'"
                " AND pd_version = %s AND lgd_version = %s AND rule_version = %s",
                key,
            ).fetchone()
        if found is None:
            self.missing(*key)
            return None
        self._thresholds[key] = float(found[0])
        return self._thresholds[key]

    def missing(self, month: date, pd_version: str, lgd_version: str, rule_version: str) -> None:
        """No threshold of ``month`` for the pair and rule in use: return None, and alert
        when the flow did write thresholds of that month, for another pair or rule. That
        is a champion changed outside the flow (D-225, E-121): no loan of the month can
        pass, so the investor would buy nothing. Once per month and pair; a month with no
        threshold at all (not reached yet, or before the first rule) is not alerted, and
        is looked at again after ``LOOK_AGAIN`` seconds, never on every loan."""
        key = (month, pd_version, lgd_version, rule_version)
        now = time.monotonic()
        if key in self._missing or now - self._looked.get(key, -LOOK_AGAIN) < LOOK_AGAIN:
            return None
        self._looked[key] = now
        try:
            with self.pool.connection(timeout=2.0) as conn:
                other = conn.execute(
                    "SELECT 1 FROM serving.thresholds WHERE month = %s LIMIT 1", (month,)
                ).fetchone()
                if other is not None:
                    alerts.record(alerts.no_threshold(*key), conn)
                    self._missing.add(key)
        except Exception as error:  # noqa: BLE001 - the answer must not depend on it
            log.warning("could not check the thresholds of %s: %r", month, error)
        return None

    def first(self, loan_id: int) -> First | None:
        """The first prediction stored for a loan, the one made when it was listed, with
        the listing as delivered (D-242); None if the loan was never scored. Only reads."""
        with self.pool.connection() as conn:
            found = conn.execute(
                f"SELECT {', '.join(ANSWER)}, request FROM serving.predictions "  # noqa: S608 - fixed names
                "WHERE loan_id = %s ORDER BY prediction_id LIMIT 1",
                (loan_id,),
            ).fetchone()
        if found is None:
            return None
        values = dict(zip(ANSWER, found[:-1], strict=True))
        if isinstance(values["listed"], date):
            values["listed"] = values["listed"].isoformat()
        return First(values, found[-1])

    def record(self, row: RequestRow) -> bool:
        """Write a request with no prediction (rejected, refused, failed); best effort."""
        try:
            with self.pool.connection(timeout=2.0) as conn, conn.transaction():
                _insert_request(conn, row)
            return True
        except Exception as error:  # noqa: BLE001 - the answer must not depend on it
            log.warning("request %s not recorded: %r", row.request_id, error)
            return False


def _read(
    conn: Connection[Any], loans: list[int], pd_version: Any, lgd_version: Any
) -> dict[int, dict[str, Any]]:
    rows = conn.execute(
        f"SELECT {', '.join(ANSWER)} FROM serving.predictions "  # noqa: S608 - fixed names
        "WHERE loan_id = ANY(%s) AND pd_version = %s AND lgd_version = %s",
        (loans, pd_version, lgd_version),
    ).fetchall()
    out = {}
    for r in rows:
        values = dict(zip(ANSWER, r, strict=True))
        if isinstance(values["listed"], date):
            values["listed"] = values["listed"].isoformat()
        out[int(values["loan_id"])] = values
    return out


STORED: Final = "purchase_id, client, order_id, prediction_id, loan_id, amount, policy, at"


def _lock(conn: Connection[Any], *parts: Any) -> None:
    """A lock held until the transaction ends, on a name made of ``parts``."""
    name = ":".join(str(p) for p in parts)
    conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (name,))


def _purchase(conn: Connection[Any], row: RequestRow, client: str, order: Order) -> Outcome:
    _lock(conn, "order", client, order.order_id)
    found = conn.execute(
        f"SELECT {STORED} FROM serving.purchases "  # noqa: S608 - fixed names
        "WHERE client = %s AND order_id = %s",
        (client, order.order_id),
    ).fetchone()
    existing = None if found is None else Stored(*found)
    answer = conn.execute(
        "SELECT prediction_id, loan_id, ead, covered, minimum, passes"
        " FROM serving.predictions WHERE prediction_id = %s",
        (order.prediction_id,),
    ).fetchone()
    prediction = None if answer is None else Prediction(*answer)
    held = Decimal(0)
    if existing is None and prediction is not None:
        _lock(conn, "loan", client, prediction.loan_id)
        total = conn.execute(
            "SELECT coalesce(sum(amount), 0) FROM serving.purchases"
            " WHERE client = %s AND loan_id = %s",
            (client, prediction.loan_id),
        ).fetchone()
        held = Decimal(total[0]) if total else Decimal(0)
    outcome = judge(order, existing, prediction, held)
    if outcome.status != "created":
        return outcome
    inserted = conn.execute(
        "INSERT INTO serving.purchases (request_id, client, order_id, prediction_id,"  # noqa: S608 - fixed names
        " loan_id, amount, policy) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        f" RETURNING {STORED}",
        (row.request_id, client, order.order_id, order.prediction_id, outcome.loan_id,
         order.amount, outcome.policy),
    ).fetchone()  # fmt: skip
    assert inserted is not None  # noqa: S101 - RETURNING always gives the row
    return Outcome("created", loan_id=outcome.loan_id, policy=outcome.policy,
                   stored=Stored(*inserted))  # fmt: skip
