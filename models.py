"""
CSVスキーマ定義（契約書）。
3アプリ間でカラム名・型・順序を統一するための唯一の信頼源。

設計方針:
- dataclassで定義し、CSVヘッダーはフィールド順に自動決定
- 各アプリはこのモデルを参照してCSVを読み書きする
- 最悪このモジュールだけimportすれば、csv.DictReaderで手動復旧できる
"""

from dataclasses import dataclass, fields, asdict
from datetime import datetime
from typing import ClassVar, Type, TypeVar

T = TypeVar("T")


def fieldnames(cls: Type[T]) -> list[str]:
    """
    dataclassからCSVヘッダー一覧を取得。
    HEADER_MAPがあればCSVヘッダー名に逆変換する。
    HEADER_MAPとClassVar(__class_vars__)はスキップ。
    """
    reverse_map = {v: k for k, v in getattr(cls, "HEADER_MAP", {}).items()}
    return [
        reverse_map.get(f.name, f.name)
        for f in fields(cls)
        if f.name != "HEADER_MAP"
    ]


def from_row(cls: Type[T], row: dict[str, str]) -> T:
    """
    csv.DictReaderの1行(全てstr)をdataclassに変換。
    型ヒントに基づいてbool/intを自動変換する。
    HEADER_MAPがあればCSVヘッダー名→フィールド名の変換も行う。
    """
    header_map = getattr(cls, "HEADER_MAP", {})
    mapped_row = {}
    for key, val in row.items():
        field_name = header_map.get(key, key)
        mapped_row[field_name] = val

    converted = {}
    for f in fields(cls):
        raw = mapped_row.get(f.name, "")
        if f.type is bool:
            converted[f.name] = raw.lower() in ("true", "1", "yes")
        elif f.type is int:
            converted[f.name] = int(raw) if raw else 0
        else:
            converted[f.name] = str(raw).strip() if raw else ""
    return cls(**converted)


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class SettlementRecord:
    """スクレイピングツールが取得する精算データ（駐車場管理dashboardからのエクスポート）"""
    精算機端末番号: str = ""
    データ種別: str = ""
    精算連番: str = ""
    車室番号: str = ""
    入庫日時: str = ""
    精算日時: str = ""
    取扱区分番号: str = ""
    取扱区分名称: str = ""
    駐車時間: str = ""
    駐車料金: int = 0
    釣銭預り金: int = 0
    超過残金: int = 0
    保留金: int = 0
    未収金: int = 0
    現金額: int = 0
    投入金額: int = 0
    払出金額: int = 0
    サービス券枚数: int = 0
    サービス券割引額: int = 0
    定期券番号_駐車券番号: str = ""
    プリペイド利用額: int = 0
    クレジット決済額: int = 0
    WEB法人決済額: int = 0
    WEB決済額: int = 0
    QR決済額: int = 0
    電子マネー決済額: int = 0
    電子マネーブランド: str = ""
    クーポン割引額: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        # CSVヘッダーとフィールド名の差異を吸収
        d["定期券番号/駐車券番号"] = d.pop("定期券番号_駐車券番号")
        return d

    # CSVヘッダー名 → dataclassフィールド名のマッピング
    HEADER_MAP: ClassVar[dict[str, str]] = {
        "定期券番号/駐車券番号": "定期券番号_駐車券番号",
    }


@dataclass
class VehicleRecord:
    """未紐付け車両情報 → unlinked_vehicles.csv"""
    id: str = ""
    vehicle_number: str = ""
    detected_at: str = ""
    camera_ip: str = ""
    camera_channel: str = ""
    xml_file_path: str = ""
    detection_image_path: str = ""
    plate_image_path: str = ""
    is_linked: bool = False
    created_at: str = ""

    def __post_init__(self) -> None:
        if not self.created_at:
            self.created_at = _now()

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class LinkedSettlement:
    """ナンバー紐付け済み清算データ → linked_settlement.csv"""
    id: str = ""
    vehicle_number: str = ""
    detection_id: str = ""
    データ種別: str = ""
    車室番号: str = ""
    入庫日時: str = ""
    精算日時: str = ""
    駐車時間: str = ""
    駐車料金: int = 0
    未収金: int = 0

    def to_dict(self) -> dict:
        return asdict(self)

