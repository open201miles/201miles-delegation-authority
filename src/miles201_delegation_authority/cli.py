from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from .capture import (
    CaptureIssuanceRequest,
    ProviderConsumerActivation,
    TrustStore,
    build_issuance_plan,
    canonical_bytes,
)
from .errors import AuthorityError

_MAX_INPUT_BYTES = 262_144
_MAX_JSON_DEPTH = 16


def _precheck_json_depth(text: str) -> None:
    depth = 0
    in_string = False
    escaped = False
    for character in text:
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character in "[{":
            depth += 1
            if depth > _MAX_JSON_DEPTH:
                raise AuthorityError("contract exceeds structure limits")
        elif character in "]}":
            depth -= 1


def _is_reparse(info: os.stat_result) -> bool:
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & reparse_flag)


def _read(path: str) -> object:
    source = Path(path)
    before = source.lstat()
    if _is_reparse(before):
        raise AuthorityError(f"input must not be a symlink or reparse point: {source.name}")

    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(source, flags)
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode):
            raise AuthorityError(f"input must be a regular file: {source.name}")
        if (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
            raise AuthorityError(f"input changed while opening: {source.name}")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read(_MAX_INPUT_BYTES + 1)
    finally:
        os.close(descriptor)

    if len(raw) > _MAX_INPUT_BYTES:
        raise AuthorityError(f"input exceeds 256 KiB: {source.name}")
    text = raw.decode("utf-8")
    _precheck_json_depth(text)
    try:
        return json.loads(text)
    except RecursionError as error:
        raise AuthorityError("contract exceeds structure limits") from error


def _safe_write(path: str, data: bytes) -> None:
    target = Path(path)
    try:
        existing = target.lstat()
    except FileNotFoundError:
        existing = None
    if existing is not None and _is_reparse(existing):
        raise AuthorityError(f"output must not be a symlink or reparse point: {target.name}")
    if not target.parent.is_dir():
        raise AuthorityError(f"output parent does not exist: {target.parent}")

    descriptor, staged_name = tempfile.mkstemp(
        prefix=f".{target.name}.",
        suffix=".tmp",
        dir=target.parent,
    )
    staged = Path(staged_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staged, target)
    except BaseException:
        staged.unlink(missing_ok=True)
        raise


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="201miles-delegation-authority")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("issue-plan", help="validate and build a path-free issuance plan")
    plan.add_argument("--request", required=True)
    plan.add_argument("--activation", required=True)
    plan.add_argument("--trust-store", required=True)
    plan.add_argument("--out")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "issue-plan":
            request = CaptureIssuanceRequest.from_dict(_read(args.request))
            activation = ProviderConsumerActivation.from_dict(_read(args.activation))
            trust = TrustStore.from_dict(_read(args.trust_store))
            plan = build_issuance_plan(request, activation, trust, now=datetime.now(UTC))
            encoded = canonical_bytes(plan) + b"\n"
            if args.out:
                _safe_write(args.out, encoded)
            else:
                sys.stdout.buffer.write(encoded)
            return 0
    except (AuthorityError, OSError, ValueError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
