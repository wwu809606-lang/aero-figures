"""Custodian only. Inspect recorded inbound context without exporting private text.

Review hints, unknown messages and artifacts independently. A quiet scan does
not certify blindness. Never give this report or the watch terms to an author.
"""
import argparse
import hashlib
import json
from pathlib import Path
import unicodedata


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def inspect(session, briefs, terms):
    """Check exact user messages (in order), including the release and repairs."""
    if not briefs or any(not b.strip() for b in briefs):
        raise ValueError("Need frozen neutral brief(s)")
    watch = [norm(t.strip()) for t in terms if t.strip()]
    if not watch:
        raise ValueError("Need private terms from the held-out material")
    flags = []
    messages = []
    seen = set()
    calls = set()
    records = 0
    started = False
    bootstrap = False

    def record(label, line, obj, reason=""):
        text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, sort_keys=True)
        normalized = norm(text)
        hits = [i+1 for i,t in enumerate(watch) if t in normalized]
        if hits or reason:
            flags.append(dict(channel=label, line=line, reason=reason or "watch term",
                              term_numbers=hits, sha256=digest(text)))

    with Path(session).open(encoding="utf-8") as stream:
        for line,raw in enumerate(stream, 1):
            event = json.loads(raw)
            kind = event.get("type")
            p = event.get("payload", {})
            if not isinstance(p, dict):
                record(str(kind),line,p,"unknown format")
                continue
            if kind in ("session_meta","turn_context","world_state","compacted"):
                seen.add(kind)
                record(kind,line,p,"prior context summary" if kind=="compacted" else "")
                continue
            if kind!="response_item":
                continue
            records += 1
            role,typ = p.get("role"),p.get("type","")
            if typ.endswith("_call"):
                started = True
                if p.get("call_id"):
                    calls.add(p["call_id"])
            elif typ.endswith("_call_output"):
                if not started or p.get("call_id") not in calls:
                    record(typ,line,p.get("output",p),"inherited or unmatched tool output")
            elif role=="user":
                blocks=p.get("content",[])
                if (not bootstrap and not messages and isinstance(blocks,list) and len(blocks) in (1,2) and
                    blocks[0].get("text","").startswith("# AGENTS.md instructions") and
                    all(b.get("type")=="input_text" for b in blocks) and not started):
                    bootstrap = True
                    record("bootstrap",line,p)
                    continue
                if (not isinstance(blocks,list) or len(blocks)!=1 or
                        blocks[0].get("type")!="input_text"):
                    record("user",line,p,"unmatched attachment or multipart input")
                    continue
                text=blocks[0].get("text","")
                i=len(messages)
                reason=""
                if i>=len(briefs) or text!=briefs[i]:
                    reason="unexpected brief"
                elif i==0 and started:
                    reason="activity before initial brief"
                record("user",line,text,reason)
                messages.append(digest(text))
            elif role in ("developer","system") or typ=="additional_tools":
                record(role or typ,line,p)
            elif role=="assistant" and not messages:
                record("assistant",line,p,"history before brief")
            elif role!="assistant" and typ!="reasoning":
                record(typ,line,p,"unclassified inbound event")
    missing = sorted({"session_meta","turn_context"}-seen)
    if not records or len(messages)!=len(briefs):
        missing.append("brief sequence")
    status="INCOMPLETE" if missing else ("HOLD" if flags else "REVIEW")
    return dict(status=status, missing=missing, flags=flags, actual_brief_hashes=messages,
                response_items=records, session_sha256=hashlib.sha256(Path(session).read_bytes()).hexdigest())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session",type=Path)
    parser.add_argument("--brief",type=Path,action="append",required=True)
    parser.add_argument("--private-terms",type=Path,required=True)
    args=parser.parse_args()
    report=inspect(args.session,[p.read_text(encoding="utf-8") for p in args.brief],
                   args.private_terms.read_text(encoding="utf-8").splitlines())
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if report["status"]=="REVIEW" else 2)
