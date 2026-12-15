"""Attach the three curated Code Patch exercises to the existing CS201 quizzes."""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from voice_tutor.models import Assignment, CodePatch


ASSIGNMENT_CODES = {
    "Dynamic Programming": "A_2866DD",
    "Greedy Algorithms": "A_E05C58",
    "Graphs": "A_2087BB",
}
# Each tuple alternates visible source and the answer to a blank.
EXERCISES = {
    "Dynamic Programming": (
        "Minimum coin count\nComplete min_coins(coins, amount). You may reuse any coin. "
        "Return the fewest coins needed to make the amount, or -1 if it is impossible. "
        "Denominations are positive integers and amount is nonnegative. "
        "For [1, 3, 4] and 6 the answer is 2 (3 + 3). For [4] and 6 it is -1.",
        (
            "def min_coins(coins, amount):\n    unreachable = amount + 1\n"
            "    best = [unreachable] * (amount + 1)\n    best[0] = ", "0",
            "\n    for total in range(1, amount + 1):\n        for coin in coins:\n"
            "            if coin <= total:\n                best[total] = min(best[total], ",
            "1 + best[total - coin]",
            ")\n    return -1 if best[amount] == unreachable else best[amount]\n",
        ),
    ),
    "Greedy Algorithms": (
        "One room, many meetings\nComplete max_meetings(intervals) to return the largest "
        "number of non-overlapping meetings one room can host. Each pair is (start, end) "
        "with start < end. A meeting can start when the previous one ends. "
        "For [(0, 5), (1, 2), (2, 4), (4, 6)] the answer is 3. For [] it is 0.",
        (
            "def max_meetings(intervals):\n    count = 0\n    last_end = float('-inf')\n"
            "    for start, end in sorted(intervals, key=lambda meeting: ", "meeting[1]",
            "):\n        if ", "start >= last_end",
            ":\n            count += 1\n            last_end = end\n    return count\n",
        ),
    ),
    "Graphs": (
        "Fewest hops\nComplete min_hops(graph, start, goal) for an unweighted directed "
        "graph given as an adjacency list. Missing keys have no outgoing edges. Return "
        "the fewest edges from start to goal, or -1 if unreachable. "
        "For {'A': ['B'], 'B': ['A', 'C']} the answer from A to C is 2 and from C to A is -1.",
        (
            "from collections import deque\n\ndef min_hops(graph, start, goal):\n"
            "    queue = deque([(start, 0)])\n    seen = {start}\n    while queue:\n"
            "        node, hops = ", "queue.popleft()",
            "\n        if node == goal:\n            return hops\n"
            "        for neighbor in graph.get(node, []):\n            if neighbor not in seen:\n"
            "                seen.add(neighbor)\n                queue.append((neighbor, ",
            "hops + 1", "))\n    return -1\n",
        ),
    ),
}


class Command(BaseCommand):
    help = __doc__

    @transaction.atomic
    def handle(self, *args, **options):
        results = []
        for topic, (question, parts) in EXERCISES.items():
            try:
                assignment = Assignment.objects.select_for_update(of=("self",)).get(
                    code=ASSIGNMENT_CODES[topic], topic__name=topic,
                )
            except Assignment.DoesNotExist as exc:
                raise CommandError(f"Missing CS201 assignment for {topic}. All changes rolled back.") from exc
            segments = [{"answer" if i % 2 else "text": part} for i, part in enumerate(parts)]
            patch, created = CodePatch.objects.get_or_create(
                assignment=assignment, defaults={"question": question, "segments": segments}
            )
            if patch.question != question or patch.segments != segments:
                raise CommandError(f"{assignment.code} already has a different patch. All changes rolled back.")
            if assignment.oral_defense_enabled:
                assignment.oral_defense_enabled = False
                assignment.save(update_fields=["oral_defense_enabled"])
            results.append(f"{assignment.code} ({topic}): {'attached' if created else 'already attached'}")
        self.stdout.write("\n".join(results))
