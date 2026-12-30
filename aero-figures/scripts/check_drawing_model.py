"""Compare actual drawing turn IDs with a model resolved from the live inventory."""
import argparse,json
from pathlib import Path

def check(expected, sessions, effort=None):
    if not expected.strip() or not sessions:
        raise ValueError("Need a live selection and actual sessions")
    verified=[]
    for file in sessions:
        with Path(file).open(encoding="utf-8") as stream:
            models=[]
            efforts=[]
            for line in stream:
                event=json.loads(line)
                if event.get("type")=="turn_context":
                    efforts.append(event["payload"].get("effort"))
                    models.append(event["payload"].get("model"))
        if not models or any(model!=expected for model in models):
            raise ValueError(f"Missing or conflicting model in {Path(file).name}")
        if effort and any(value!=effort for value in efforts):
            raise ValueError(f"Missing or conflicting effort in {Path(file).name}")
        verified.append({"record":Path(file).name,"model":expected,"turns":len(models),"efforts":list(dict.fromkeys(efforts))})
    return verified

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--expected",required=True)
    cli.add_argument("--effort")
    cli.add_argument("sessions",nargs="+")
    args=cli.parse_args()
    print(json.dumps(check(args.expected,args.sessions,args.effort)))
