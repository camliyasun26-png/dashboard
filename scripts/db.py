# -*- coding: utf-8 -*-
"""数据访问层：连接池、查询封装、数据版本号。"""
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

import config
from queries import SQL_VERSION

_engine: Engine | None = None


def engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_engine(
            config.dsn(),
            pool_pre_ping=True,
            pool_recycle=1800,
            pool_size=5,
            max_overflow=5,
            connect_args={"connect_timeout": 5},
        )
    return _engine


def query(sql: str, params: dict | None = None) -> pd.DataFrame:
    with engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def data_version() -> tuple[int, float, int]:
    """基础表的数据指纹：行数 + 金额合计 + 最大 id。用于判断是否需要重绘。"""
    row = query(SQL_VERSION).iloc[0]
    return int(row["n"]), float(row["s"] or 0), int(row["max_id"] or 0)
