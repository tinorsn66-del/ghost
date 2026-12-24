import json, hashlib, pathlib, sqlite3
p=pathlib.Path(__file__).parent.resolve()
read=lambda a:[json.loads(line) for line in a.read_text().splitlines()]
a=p/"FIXTURE_ROUNDS.jsonl"; b=p/"replay_final/FIXTURE_ROUNDS.jsonl"
ra,rb=read(a),read(b)
if ra!=rb:raise RuntimeError("structured replay differs")
canonical="\n".join(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False) for x in ra).encode()
meta=json.loads((p/"REPLAY_CHECK.json").read_text())
if hashlib.sha256(canonical).hexdigest()!=meta["canonical_sha256"]:raise RuntimeError("canonical digest")
s1=json.loads((p/"FIXTURE_SUMMARY.json").read_text());s2=json.loads((p/"replay_final/FIXTURE_SUMMARY.json").read_text())
if s1["cases"]!=s2["cases"]:raise RuntimeError("case mismatch")
for db in (p/"replay_final/fixture_databases").glob("*/fixture.sqlite3"):
    c=sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)
    if c.execute("PRAGMA integrity_check").fetchone()[0]!="ok" or c.execute("PRAGMA foreign_key_check").fetchall():raise RuntimeError("replay database integrity")
    c.close()
print("canonical rounds equal",len(ra),"cases equal",len(s1["cases"]),"raw bytes equal",a.read_bytes()==b.read_bytes())

