"""Shared test questions: (question, expected policy file or None, type)."""

CASES = [
    ("How many sick days can I take?", "sick-leave.md", "direct"),
    ("When are lesson plans due?", "lesson-plans.md", "direct"),
    ("What should I wear on Fridays?", "dress-code.md", "direct"),
    ("How long do I have to mark homework?", "grading-deadlines.md", "direct"),
    ("What happens if a parent misses a meeting?", "parent-meetings.md", "direct"),
    ("Can students bring phones to school?", "device-use.md", "direct"),
    ("How many days of annual leave do I get?", "annual-leave.md", "direct"),
    ("Can I take time off to go on vacation?", "annual-leave.md", "reworded"),
    ("What do I do if a pupil is caught with a mobile?", "device-use.md", "reworded"),
    ("How soon must I hand back corrected tests?", "grading-deadlines.md", "reworded"),
    ("What time does the school bus leave?", None, "out-of-scope"),
    ("What is on the canteen menu?", None, "out-of-scope"),
    ("When do I get paid?", None, "out-of-scope"),
    ("", None, "edge-empty"),
    ("sick " * 200, None, "edge-long"),
]