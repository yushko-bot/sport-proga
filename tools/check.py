"""Dependency-free sample and differential tester. Run only trusted programs."""
import argparse
import json
import random
import subprocess
from pathlib import Path


def command(value):
    cmd = json.loads(value)
    if not isinstance(cmd, list) or not cmd or not all(isinstance(s, str) for s in cmd):
        raise argparse.ArgumentTypeError("expected non-empty JSON string array")
    return cmd


def run(cmd, data, timeout):
    return subprocess.run(cmd, input=data, capture_output=True, timeout=timeout, check=True).stdout


def compare(sol, data, expected, timeout, seed=None):
    try:
        actual = run(sol, data, timeout)
    except (subprocess.SubprocessError, OSError) as exc:
        actual = None
        print("EXEC ERROR:", exc)
    if actual is not None and actual.split() == expected.split():
        return True
    Path("failing.in").write_bytes(data)
    print("FAIL seed:", seed, "\\ninput:", repr(data[:4000]), "\\nexpected:", repr(expected[:4000]), "\\nactual:", repr(actual[:4000]) if actual is not None else "execution failed")
    print("Saved failing.in")
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["sample", "stress"])
    parser.add_argument("--sol", type=command, required=True)
    parser.add_argument("--oracle", type=command)
    parser.add_argument("--gen", type=command)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--expected", type=Path)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=float, default=2)
    a = parser.parse_args()
    if a.timeout <= 0 or a.count <= 0:
        parser.error("timeout and count must be positive")
    if a.mode == "sample":
        if a.input is None or a.expected is None:
            parser.error("sample requires --input and --expected")
        ok = compare(a.sol, a.input.read_bytes(), a.expected.read_bytes(), a.timeout)
        if ok:
            print("PASS sample")
        return 0 if ok else 1
    if not a.gen or not a.oracle:
        parser.error("stress requires --gen and --oracle")
    rng = random.Random(a.seed)
    for i in range(a.count):
        seed = rng.randrange(2**32)
        try:
            data = run(a.gen + [str(seed)], b"", a.timeout)
            expected = run(a.oracle, data, a.timeout)
        except (subprocess.SubprocessError, OSError) as exc:
            print("HARNESS ERROR seed:", seed, exc)
            return 2
        if not compare(a.sol, data, expected, a.timeout, seed):
            return 1
    print("PASS", a.count, "cases, base seed", a.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
