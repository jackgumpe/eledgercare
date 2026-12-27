"""Finite tests of causal decision rules. No model, torch, or reference token tape."""
from itertools import product

EOS = 2
VOCAB = (0, 1, EOS)
WIDTH = 3


def check(cond, message):
    if not cond:
        raise ValueError(message)


def serial(decide, width):
    result = ()
    for _ in range(width):
        result += (decide(result),)
    return result


def sweep(decide, guess):
    # Every row sees the *old* prefix. Rows past the first stop stay stopped.
    return tuple(decide(guess[:i]) for i in range(len(guess)))


def verified(guess, rows):
    # A first disagreement still supplies one true correction.
    for n, (a, b) in enumerate(zip(guess, rows, strict=True), 1):
        if b == EOS or a != b:
            return rows[:n]
    return rows


def exhaustive():
    # Include all mappings on nonterminal binary prefixes of length 0, 1 and 2.
    prefixes = tuple(p for n in range(WIDTH) for p in product((0, 1), repeat=n))
    counts = [0] * (WIDTH + 1)
    total = 0
    for assignment in product(VOCAB, repeat=len(prefixes)):
        table = dict(zip(prefixes, assignment, strict=True))

        def decide(prefix):
            return EOS if EOS in prefix else table[prefix]

        target = serial(decide, WIDTH)
        for guess in product(VOCAB, repeat=WIDTH):
            state = guess
            for round_number in range(1, WIDTH + 1):
                rows = sweep(decide, state)
                check(rows[:round_number] == target[:round_number], "prefix invariant")
                if round_number == 1:
                    segment = verified(guess, rows)
                    check(segment and segment == target[:len(segment)], "unsafe commit")
                    check(EOS not in segment[:-1], "past stop")
                    counts[len(segment)] += 1
                state = rows
            check(state == target == sweep(decide, state), "fixed point")
            total += 1
    check(total == sum(counts) == 3**7 * 3**3, "incomplete enumeration")
    print(f"{total} map/guess cases. First block lengths 1, 2, 3 including stop {counts[1:]}")


def witnesses():
    # An error moves one place per sweep in the worst case.
    copy = lambda prefix: prefix[-1] if prefix else 1
    trail = [(0, 0, 0)]
    for _ in range(3):
        trail.append(sweep(copy, trail[-1]))
    check(trail == [(0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)], "tight bound")
    check(verified(trail[0], trail[1]) == (1,), "matching suffix after an error")
    # A second row that ignores the new guard can agree with the draft yet be wrong.
    guard = lambda prefix: EOS if prefix == (1,) else 1
    guess = (1, 1)
    stale = (guard(()),) * 2
    check(verified(guess, stale) == guess != serial(guard, 2), "stale guard")
    check(verified(guess, sweep(guard, guess)) == (1, EOS), "first stop")
    # A bidirectional simultaneous update can exchange the bits forever.
    swap = lambda state: state[::-1]
    check(swap((0, 1)) == (1, 0) and swap((1, 0)) == (0, 1), "two-cycle")
    print("Three-sweep worst case, invalid suffix, stale guard, stop and two-cycle witnessed")


if __name__ == "__main__":
    exhaustive()
    witnesses()
