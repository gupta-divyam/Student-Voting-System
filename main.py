import json
from pathlib import Path

folder = Path(__file__).resolve().parent


def load(name, default):
    p = folder / name
    if not p.exists():
        return default

    with p.open(encoding="utf-8") as f:
        return json.load(f)


def save(name, data):
    p = folder / name
    t = p.with_suffix(".tmp")

    with t.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    t.replace(p)


def valid(x):
    return x.isascii() and x.isalnum()


def check(c, v):
    if not isinstance(c, list):
        raise ValueError("Invalid candidates")

    names = set()

    for n in c:
        if not isinstance(n, str) or not n.strip():
            raise ValueError("Invalid candidate name")

        x = " ".join(n.split()).casefold()

        if x in names:
            raise ValueError("Duplicate candidate")

        names.add(x)

    if not isinstance(v, dict):
        raise ValueError("Invalid votes")

    s = v.get("students")
    x = v.get("counts")

    if not isinstance(s, list) or not isinstance(x, dict):
        raise ValueError("Invalid voting data")

    seen = set()

    for i in s:
        if not isinstance(i, str) or not valid(i):
            raise ValueError("Invalid student ID")

        if i != i.upper() or i in seen:
            raise ValueError("Invalid or duplicate ID")

        seen.add(i)

    for n, k in x.items():
        if n not in c or type(k) is not int or k < 0:
            raise ValueError("Invalid vote count")

    if sum(x.values()) != len(s):
        raise ValueError("Vote total does not match")


def add(c):
    n = " ".join(input("Candidate name: ").split())

    if not n:
        print("Enter a name")
        return

    for i in c:
        if " ".join(i.split()).casefold() == n.casefold():
            print("Candidate already registered")
            return

    c.append(n)
    save("candidates.json", c)
    print("Candidate registered")


def vote(c, v):
    if not c:
        print("No candidates registered")
        return

    s = input("Student ID: ").strip().upper()

    if not valid(s):
        print("Use letters and numbers only")
        return

    if s in v["students"]:
        print("You have already voted")
        return

    for i, n in enumerate(c, 1):
        print(i, n)

    x = input("Candidate number: ").strip()

    for i, n in enumerate(c, 1):
        if x == str(i):
            v["students"].append(s)
            v["counts"][n] = v["counts"].get(n, 0) + 1
            save("votes.json", v)
            print("Vote recorded")
            return

    print("Invalid candidate number")


def show(c, v):
    if not c:
        print("No candidates registered")
        return

    x = v["counts"]
    total = sum(x.values())
    best = max(x.values(), default=0)
    winners = []

    print("\nTotal votes:", total)

    for n in c:
        k = x.get(n, 0)
        p = k * 100 / total if total else 0

        print(f"{n}: {k} votes ({p:.2f}%)")

        if k == best:
            winners.append(n)

    if total == 0:
        print("No votes yet")
    elif len(winners) == 1:
        print("Winner:", winners[0])
    else:
        print("Tie:", ", ".join(winners))


def main():
    c = load("candidates.json", [])
    v = load("votes.json", {"students": [], "counts": {}})

    check(c, v)

    while True:
        print("\nStudent Election Voting System")
        print("1. Register candidate")
        print("2. Cast vote")
        print("3. Show results")
        print("4. Exit")

        x = input("Choose: ").strip()

        if x == "1":
            add(c)
        elif x == "2":
            vote(c, v)
        elif x == "3":
            show(c, v)
        elif x == "4":
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        print("Election error:", e)
    except (EOFError, KeyboardInterrupt):
        print()
