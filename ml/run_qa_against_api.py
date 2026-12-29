import csv, json, sys, urllib.request

API = sys.argv[1].rstrip("/") # e.g. https://abc123.execute-api.us-east-1.amazonaws.com
ok = total = 0

with open("data_test/qa_test.csv", newline="") as f:
    for row in csv.DictReader(f):
        req = urllib.request.Request(
            API + "/tickets",
            data=json.dumps({"message": row["message"]}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        got = json.load(urllib.request.urlopen(req))
        total += 1
        ok += got["category"] == row["category"]
        print("OK " if got["category"] == row["category"] else "BAD", row["category"], "->", got["category"], got["confidence"], "|", row["message"][:50])

print(f"Live API accuracy: {ok}/{total} = {ok/total:.0%}")