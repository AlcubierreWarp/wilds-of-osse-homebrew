#!/usr/bin/env python3
"""Give each player character's portal page its own code (the player lock in portal.py).
  python3 tools/osse/portal_codes.py              a new code for every player character with no code yet
  python3 tools/osse/portal_codes.py --new NAME   a new code for one page (e.g. --new gus), replacing the old one
  python3 tools/osse/portal_codes.py --new all    new codes for every page
GUS's page uses the same code as Gus's memory archive (relay/gus/deploy.sh --new-player-code); after a new archive code,
run --new gus to bring his page in line.
Each code (like ABCD-EFGH) goes to the macOS Keychain (service osse-portal-<page>) and to the Gus relay's hub.json, where
the table hub's game master section shows it. Only its SHA-256 goes into this public repository, in portal/codes.json.
Then rebuild the pages (python3 tools/osse/pages.py), commit and push. Needs the default AWS profile signed in."""
import hashlib, json, os, secrets, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pages, portal

ALPHA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
AWS = ["aws", "--profile", "default", "--region", "ca-central-1"]


def new_code():
    c = "".join(secrets.choice(ALPHA) for _ in range(8))
    return c[:4] + "-" + c[4:]


def aws(*args):
    return subprocess.run(AWS + list(args), check=True, capture_output=True, text=True).stdout.strip()


def main():
    g = json.load(open(os.path.join(pages.VAULT, ".osse", "graph.json"), encoding="utf-8"))
    site = portal.PortalSite(g, True)
    names = {site.slugs[n["id"]]: n["id"] for n in portal.pcs(site)}
    hashes = portal.codes()
    want = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--new" else None
    if want and want != "all" and want not in names:
        sys.exit(f"No portal page '{want}'. Pages: {', '.join(sorted(names))}")
    todo = [s for s in names if (want == "all" or want == s or (not want and s not in hashes))]
    if not todo:
        print("Every portal page already has a code. Use --new NAME to replace one."); return
    bucket = "osse-gus-relay-" + aws("sts", "get-caller-identity", "--query", "Account", "--output", "text")
    with tempfile.TemporaryDirectory() as d:
        hub_path = os.path.join(d, "hub.json")
        try:
            aws("s3", "cp", f"s3://{bucket}/hub.json", hub_path)
            hub = json.load(open(hub_path, encoding="utf-8"))
        except subprocess.CalledProcessError:
            hub = {"codes": {}}
        portal_codes = hub.setdefault("codes", {}).setdefault("portal", {})
        for s in todo:
            code = hub["codes"].get("gus") if s == "gus" and hub["codes"].get("gus") else new_code()
            subprocess.run(["security", "add-generic-password", "-U", "-a", "osse", "-s", f"osse-portal-{s}", "-w", code], check=True)
            portal_codes[s] = {"name": names[s], "code": code}
            hashes[s] = hashlib.sha256(code.encode()).hexdigest()
        json.dump(hub, open(hub_path, "w", encoding="utf-8"), ensure_ascii=False)
        aws("s3", "cp", hub_path, f"s3://{bucket}/hub.json", "--content-type", "application/json")
    os.makedirs(portal.OUT, exist_ok=True)
    with open(portal.CODES, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(hashes.items())), f, indent=1)
        f.write("\n")
    print(f"New codes for: {', '.join(names[s] for s in todo)}. They show in the hub's game master section. Rebuild the pages, commit and push.")


if __name__ == "__main__":
    main()
