import csv
import json
import sys
import urllib.error
import urllib.request

API = sys.argv[1].rstrip("/")
ok = total = 0

with open("data_test/qa_test.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        req = urllib.request.Request(
            API + "/tickets",
            data=json.dumps({"message": row["message"]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                got = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            print(f"HTTP ERROR {e.code} | {row['message'][:50]}")
            total += 1
            continue
        except urllib.error.URLError as e:
            print(f"URL ERROR {e.reason} | {row['message'][:50]}")
            total += 1
            continue

        total += 1
        passed = got.get("category") == row["category"]
        ok += int(passed)
        print(
            "OK " if passed else "BAD",
            row["category"],
            "->",
            got.get("category"),
            got.get("confidence"),
            "|",
            row["message"][:50],
        )

if total == 0:
    print("No test cases found.")
    sys.exit(1)

accuracy = ok / total
print(f"Live API accuracy: {ok}/{total} = {accuracy:.0%}")

if accuracy < 0.80:
    print("FAIL: Live API accuracy is below the 80% threshold.")
    sys.exit(1)
