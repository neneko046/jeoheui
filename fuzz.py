"""Reproducible geometry differential tests and counterexample reduction."""
import argparse
import random

from geometry import check_matrix, check_pair, geometry_configs
from graph import parse


def syllable(initial, vowel, final=0):
    return chr(0xAC00 + (initial * 21 + vowel) * 28 + final)


def programs(seed, count):
    """Generate bounded rectangular/ragged grids with deliberate comments.

    Keep at least one nonempty row and do not serialize a trailing newline:
    source geometry should not depend on the default trim policy here.
    """
    rng = random.Random(seed)
    for i in range(count):
        h, w = rng.randint(1, 5), rng.randint(1, 5)
        lengths = [w if i % 2 == 0 else rng.randint(0, w) for _ in range(h)]
        if not any(lengths):
            lengths[rng.randrange(h)] = 1
        rows = []
        for length in lengths:
            row = []
            for _ in range(length):
                if rng.randrange(5) == 0:
                    row.append(rng.choice(("x", " ", "ㅇ", "🙂")))
                else:
                    # Bias towards movement, observable operations and
                    # reversal; every vowel and consonant is still possible.
                    initial = rng.choice((11, 11, 14, 7, 6, rng.randrange(19)))
                    row.append(syllable(initial, rng.randrange(21),
                                        rng.randrange(28)))
            rows.append("".join(row))
        # Represent trailing empty rows with a sentinel delimiter; parsing
        # strips exactly one delimiter, preserving actual empty rows.
        yield "\n".join(rows) + "\n"


def minimize(text, fails, config):
    """Greedy deletion/replacement, preserving the caller's failure class.

    Returns a locally reduced witness, not a guaranteed global minimum.
    Newline normalization is deliberately avoided: candidates are tested
    under the actual parsing configuration.
    """
    if not fails(text):
        raise ValueError("Input is not a counterexample")

    def valid(candidate):
        try:
            parse(candidate, config)
        except ValueError:
            return False
        return fails(candidate)

    # Strictly decrease this cost so replacements cannot oscillate.
    simpler = ("x", "아", "하")
    def cost(value):
        return (len(value), sum(0 if c in "\nx" else 1 if c == "아"
                                else 2 if c == "하" else 3 for c in value))
    while True:
        rows = text.split("\n")
        candidates = ["\n".join(rows[:i] + rows[i + 1:])
                      for i in range(len(rows))]
        candidates += [text[:i] + text[i+1:] for i in range(len(text))]
        candidates += [text[:i] + ch + text[i+1:]
                       for i, old in enumerate(text) if old != "\n"
                       for ch in simpler if ch != old]
        for candidate in candidates:
            if cost(candidate) < cost(text) and valid(candidate):
                text = candidate
                break
        else:
            return text


def failure_kind(result, violations):
    if not result.equivalent:
        return ("equivalence", result.reason.split(":", 1)[0])
    if violations:
        return ("structural", tuple(sorted({rule for rule, _ in violations})))
    return None


def minimize_failure(text, source_config, target_config, result, violations):
    kind = failure_kind(result, violations)
    def fails(candidate):
        return failure_kind(*check_pair(candidate, source_config, target_config)) == kind
    return minimize(text, fails, source_config)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--count", type=int, default=100)
    args = parser.parse_args()
    if args.count < 0:
        parser.error("--count must be nonnegative")
    configs = geometry_configs()
    for index, text in enumerate(programs(args.seed, args.count)):
        failure = next(check_matrix(text, configs, configs), None)
        if failure is not None:
            s, t, result, violations = failure
            reduced = minimize_failure(text, s, t, result, violations)
            result, violations = check_pair(reduced, s, t)
            print("seed=%d index=%d" % (args.seed, index))
            print("source=%r target=%r" % (s, t))
            print("original=%r minimized=%r" % (text, reduced))
            print(result, violations)
            return 1
    print("%d programs, %d coordinate-geometry comparisons passed"
          % (args.count, args.count * len(configs) ** 2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
