import argparse
from .core import scout, report, status, import_csv, update_status, add_note


def main():
    parser = argparse.ArgumentParser(prog="jobpilot_india")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scout")
    sub.add_parser("report")
    sub.add_parser("status")
    imp = sub.add_parser("import-csv")
    imp.add_argument("path")
    update = sub.add_parser("update-status")
    update.add_argument("job_id", type=int)
    update.add_argument("status")
    note = sub.add_parser("note")
    note.add_argument("job_id", type=int)
    note.add_argument("text")
    args = parser.parse_args()
    if args.cmd == "scout":
        print(scout())
    elif args.cmd == "report":
        print(report())
    elif args.cmd == "status":
        print(status())
    elif args.cmd == "import-csv":
        print(import_csv(args.path))
    elif args.cmd == "update-status":
        print(update_status(args.job_id, args.status))
    elif args.cmd == "note":
        print(add_note(args.job_id, args.text))


if __name__ == "__main__":
    main()
