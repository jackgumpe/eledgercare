"""Small frozen design. Each slot starts with a fresh prefill and has its own router bank."""
SCHEDULE = [
    ["serial", 0, None], ["repeat", 0, None],
    ["hit-width", 69, 201], ["miss-marker", 69, 128827],
    ["marker-last", 70, 128827], ["marker-first", 71, 128828],
    ["unlock", 141, 128827], ["second-stop", 209, 64839], ["first-stop", 210, 201],
]
SLOTS = len(SCHEDULE)
GROUPS = {"S": list(range(SLOTS))}
POLICIES = "S"
SUITE = 2400
