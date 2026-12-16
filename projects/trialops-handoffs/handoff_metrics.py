"""Recalculate the TrialOps rule baseline from public, aggregate ticket counts.

Source: https://james-jean-data-science.s3r3bii.chatgpt.site/#trialops
This script scores the reported decisions. It never contacts the hosted app.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class HandoffCounts:
    total: int
    required: int
    caught: int
    unnecessary: int

    def __post_init__(self) -> None:
        if not 0 <= self.caught <= self.required <= self.total:
            raise ValueError("Check the total, required and caught ticket counts.")
        if not 0 <= self.unnecessary <= self.total - self.required:
            raise ValueError("Unnecessary handoffs exceed the remaining tickets.")


def percent(numerator: int, denominator: int) -> str:
    return f"{numerator / denominator:.1%}" if denominator else "undefined"


def report(counts: HandoffCounts) -> str:
    missed = counts.required - counts.caught
    flagged = counts.caught + counts.unnecessary
    correctly_unflagged = counts.total - counts.required - counts.unnecessary
    return "\n".join([
        f"Tickets: {counts.total}",
        f"Required handoffs caught: {counts.caught} of {counts.required}",
        f"Required handoffs missed: {missed}",
        f"Unnecessary handoffs: {counts.unnecessary}",
        f"Correctly left unflagged: {correctly_unflagged}",
        f"Recall: {percent(counts.caught, counts.required)}",
        f"Precision: {percent(counts.caught, flagged)}",
    ])


if __name__ == "__main__":
    baseline = HandoffCounts(total=60, required=23, caught=16, unnecessary=21)
    print(report(baseline))
