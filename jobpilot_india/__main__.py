import argparse
from .core import scout, report, status, import_csv, update_status

def main():
    p = argparse.ArgumentParser(prog="jobpilot_india")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scout")
    sub.add_parser("report")
    sub.add_parser("status")
    imp = sub.add_parser("import-csv"); imp.add_argument("path")
    upd = sub.add_parser("update-status"); upd.add_argument("job_id", type=int); upd.add_argument("status")
    a = p.parse_args()
    if a.cmd == "scout": print(scout())
    elif a.cmd == "report": print(report())
    elif a.cmd == "status": print(status())
    elif a.cmd == "import-csv": print(import_csv(a.path))
    elif a.cmd == "update-status": print(update_status(a.job_id, a.status))
if __name__ == "__main__": main()
