"""Preview already-rendered alert text. No accounts, web calls or external dependencies."""
import re
import sys

MARK = re.compile(r"(?m)^[ \t]*<!--\s*thread\s*-->[ \t]*$")


def preview(text, *, threads=False):
    """Return the root post and candidate replies, without sending anything."""
    source = text.replace("\r\n", "\n")
    parts = [part.strip() for part in MARK.split(source) if part.strip()]
    if not parts:
        raise ValueError("Nothing to display.")
    if not threads:
        return {"content": "\n\n".join(parts)}
    if len(parts) > 21:
        raise ValueError("This preview is limited to 20 replies. Shorten the alert.")
    result = {"content": parts[0]}
    if len(parts) > 1:
        result["thread"] = parts[1:]
    return result


if __name__ == "__main__":
    from argparse import ArgumentParser
    import json
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--threads", action="store_true", help="Model the newer thread format")
    options = parser.parse_args()
    try:
        print(json.dumps(preview(sys.stdin.read(), threads=options.threads), indent=2, ensure_ascii=False))
    except ValueError as exc:
        parser.error(str(exc))
