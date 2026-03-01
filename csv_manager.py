"""
CSV読み書きの薄いユーティリティ。

提供するもの:
- アトミック書き込み（.tmp → os.replace）
- リトライ付き読み取り（PermissionError対策）
- それだけ。ビジネスロジックは各アプリ側で持つ。

万が一このモジュールが壊れても、各アプリは
csv.DictReader + models.from_row() で直接CSVを読める。
"""

import csv
import os
import time
import logging
from pathlib import Path
from typing import TypeVar, Type

from .models import fieldnames, from_row

logger = logging.getLogger(__name__)

T = TypeVar("T")

MAX_RETRIES = 3
RETRY_DELAY = 0.5


def _ensure_parent(filepath: Path) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)


def read(filepath: Path, cls: Type[T]) -> list[T]:
    """
    CSV → dataclassリスト。
    ファイル未存在は空リスト。PermissionErrorはリトライ。
    """
    if not filepath.exists():
        return []

    for attempt in range(MAX_RETRIES):
        try:
            with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
                return [from_row(cls, row) for row in csv.DictReader(f)]
        except PermissionError:
            if attempt < MAX_RETRIES - 1:
                logger.warning(f"読み取りリトライ ({attempt + 1}/{MAX_RETRIES}): {filepath}")
                time.sleep(RETRY_DELAY)
            else:
                raise
    return []


def write(filepath: Path, records: list[T], cls: Type[T]) -> None:
    """
    dataclassリスト → CSV（全件上書き）。
    .tmpに書いてからos.replace()でアトミック差し替え。
    """
    _ensure_parent(filepath)
    names = fieldnames(cls)
    tmp = filepath.with_suffix(".tmp")

    try:
        with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=names)
            writer.writeheader()
            for r in records:
                writer.writerow(r.to_dict())
        os.replace(tmp, filepath)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise


def append(filepath: Path, record: T, cls: Type[T]) -> None:
    """
    1レコード追記。ファイル未存在ならヘッダー付きで新規作成。
    """
    _ensure_parent(filepath)
    names = fieldnames(cls)
    file_exists = filepath.exists() and filepath.stat().st_size > 0

    for attempt in range(MAX_RETRIES):
        try:
            with open(filepath, "a", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=names)
                if not file_exists:
                    writer.writeheader()
                writer.writerow(record.to_dict())
            return
        except PermissionError:
            if attempt < MAX_RETRIES - 1:
                logger.warning(f"追記リトライ ({attempt + 1}/{MAX_RETRIES}): {filepath}")
                time.sleep(RETRY_DELAY)
            else:
                raise

