"""AI-written MiniC front end. Run: python3 -m ai tokens FILE | python3 -m ai parse FILE"""
import sys

from .lexer import LexError, tokenize
from .parser import parse, sexp


def main(argv):
    if len(argv) != 3 or argv[1] not in ("tokens", "parse"):
        print("usage: python3 -m ai (tokens|parse) FILE", file=sys.stderr)
        return 2
    with open(argv[2], encoding="utf-8") as f:
        src = f.read()
    try:
        tokens = tokenize(src)
        if argv[1] == "tokens":
            for t in tokens:
                print(f"{t.line} {t.kind} {t.text}".rstrip())
        else:
            print(sexp(parse(tokens)))
    except LexError as e:
        print(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
