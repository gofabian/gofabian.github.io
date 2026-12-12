import os
from datetime import datetime

import pandas as pd
from pandas import DataFrame, Series

import analysis
import fileio
import htmlgen
import schedule
import sector
from log import log


def update_website_from_files(symbols: list[str], start: datetime, end: datetime):
    symbols_required = list(dict.fromkeys(symbols + sector.SECTOR_SYMBOLS + ["SPY"]))
    dfs = [fileio.df_read("../data", symbol) for symbol in symbols_required]
    update_website(symbols, dfs, start, end)


def update_website(symbols: list[str], dfs: list[DataFrame], start: datetime, end: datetime):
    write_candle_pages(symbols, dfs, start, end)
    write_timestamp_pages(symbols, start, end)
    write_timestamp_future_page(end)
    htmlgen.write_index_html()
    schedule.write_schedule_timestamp(end)


def write_candle_pages(stock_symbols: list[str], dfs: list[DataFrame], start: datetime, end: datetime):
    log(f"Writing candle pages for {start.isoformat()}...{end.isoformat()}")

    data_by_symbol = {df.attrs["symbol"]: df for df in dfs}
    symbols_required = stock_symbols + sector.SECTOR_SYMBOLS + ["SPY"]
    symbols_missing = [s for s in symbols_required if s not in data_by_symbol]
    if len(symbols_missing) > 0:
        raise Exception(f"Data is missing for symbols: {symbols_missing}")

    index_analysis_map = {}
    for index_symbol in (sector.SECTOR_SYMBOLS + ["SPY"]):
        df_195m = data_by_symbol[index_symbol]
        index_analysis = analysis.analyze_index(df_195m, start, end)
        index_analysis_map[index_symbol] = index_analysis

    for stock_symbol in stock_symbols:
        df_195m = data_by_symbol[stock_symbol]
        stock_analysis = analysis.analyze_stock(df_195m, start, end)
        df_195m = stock_analysis.df_195m
        df_1d = stock_analysis.df_1d
        df_1w = stock_analysis.df_1w

        # for each symbol+timestamp -> generate chart.html and metadata.json
        df_195m_focus = df_195m[df_195m["date"] >= start]
        for candle_195m in df_195m_focus.itertuples():
            if 'L' in candle_195m.signal_long:
                advice = 'buy'
            elif 'S' in candle_195m.signal_short:
                advice = 'sell'
            else:
                advice = ''

            if advice == '':
                continue

            if candle_195m.Index == df_195m.index[-1]:
                candle_end = end
            else:
                candle_end = schedule.get_next_timestamp(candle_195m.date, schedule.CANDLE_END_TIMES)

            if schedule.matches_any_time(candle_end, schedule.CANDLE_END_TIMES):
                candle_state = "complete"
            else:
                candle_state = "incomplete"

            candle_1d = _select_candle_1d(df_1d, candle_195m)
            candle_1w = _select_candle_1w(df_1w, candle_195m)
            candle_1d_spy = _select_candle_1d(index_analysis_map['SPY'].df_1d, candle_195m)
            candle_1w_spy = _select_candle_1w(index_analysis_map['SPY'].df_1w, candle_195m)
            sector_name = sector.STOCK_SECTOR_MAPPING[stock_symbol]
            candle_1d_sector = _select_candle_1d(index_analysis_map[sector_name].df_1d, candle_195m)
            candle_1w_sector = _select_candle_1w(index_analysis_map[sector_name].df_1w, candle_195m)

            metadata = {
                "symbol": df_195m.attrs['symbol'],
                "timestamp_start": candle_195m.date,
                "timestamp_end": candle_end,
                "state": candle_state,
                "advice": advice,
                "trend_1d": candle_1d['hl_band'],
                "trend_1w": candle_1w['hl_band'],
                "spy_trend_1d": candle_1d_spy['ema_cross'],
                "spy_trend_1w": candle_1w_spy['ema_cross'],
                "sector": sector_name,
                "sector_trend_1d": candle_1d_sector['hl_band'],
                "sector_trend_1w": candle_1w_sector['hl_band'],
            }

            candle_df = df_195m[df_195m['date'] <= candle_195m.date].tail(30).reset_index(drop=True)
            write_candle_page(metadata, candle_df)


def _select_candle_1d(df_1d, candle_195m):
    return df_1d[df_1d['date'].dt.date == candle_195m.date.date()].squeeze()


def _select_candle_1w(df_1w, candle_195m):
    def make_monday_morning(ts: Series) -> Series:
        return (ts - pd.Timedelta(days=ts.weekday())).replace(hour=9, minute=30)

    monday = make_monday_morning(candle_195m.date)
    df_1w_week = df_1w.loc[(df_1w['date'] >= monday) & (df_1w['date'] < monday + pd.Timedelta(days=7))]
    return df_1w_week.iloc[0]


def write_candle_page(metadata: dict, df: DataFrame):
    log(f"Writing candle page {metadata['timestamp_start'].isoformat()} {metadata['symbol']}")

    folder = get_candle_folder(metadata['timestamp_start'], metadata['symbol'])
    filesystem_folder = f"../{folder}"
    os.makedirs(filesystem_folder, exist_ok=True)

    htmlgen.write_chart_html(metadata["symbol"], df, f"{filesystem_folder}/chart.html")
    fileio.dict_write(f'{filesystem_folder}/metadata.json', metadata)


def write_timestamp_pages(symbols: list[str], start: datetime, end: datetime):
    candle_start = start
    while candle_start < end:
        candle_end = schedule.get_next_timestamp(candle_start, schedule.CANDLE_END_TIMES)
        if candle_end > end:
            candle_end = end

        write_timestamp_page(symbols, candle_start, candle_end)

        candle_start = schedule.get_next_timestamp(candle_start, schedule.CANDLE_START_TIMES)


def write_timestamp_page(symbols: list[str], start: datetime, end: datetime):
    log(f"Writing timestamp page start={start.isoformat()} end={end.isoformat()}")

    metadatas_candle = []
    for symbol in symbols:
        folder = get_candle_folder(start, symbol)
        metadata_path = f"../{folder}/metadata.json"
        if os.path.isfile(metadata_path):
            metadata_timestamp = fileio.dict_read(metadata_path)
            metadatas_candle.append(metadata_timestamp)

    if schedule.matches_any_time(end, schedule.CANDLE_END_TIMES):
        state = 'complete'
    else:
        state = 'incomplete'

    symbols_signal = [m['symbol'] for m in metadatas_candle]
    symbols_long = [m['symbol'] for m in metadatas_candle if m['advice'] == 'buy']
    symbols_short = [m['symbol'] for m in metadatas_candle if m['advice'] == 'sell']

    if len(metadatas_candle) > 0:
        spy_trend_1d = metadatas_candle[0]['spy_trend_1d']
        spy_trend_1w = metadatas_candle[0]['spy_trend_1w']
    else:
        spy_trend_1d = ''
        spy_trend_1w = ''

    metadata_timestamp = {
        "timestamp_start": start,
        "timestamp_end": end,
        "timestamp_previous": schedule.get_previous_timestamp(start, schedule.CANDLE_START_TIMES),
        "timestamp_next": schedule.get_next_timestamp(start, schedule.CANDLE_START_TIMES),
        "state": state,
        'symbols': symbols,
        'symbols_signal': symbols_signal,
        'symbols_long': symbols_long,
        'symbols_short': symbols_short,
        "spy_trend_1d": spy_trend_1d,
        "spy_trend_1w": spy_trend_1w,
    }

    folder = get_timestamp_folder(start)
    filesystem_folder = f"../{folder}"
    os.makedirs(filesystem_folder, exist_ok=True)

    htmlgen.write_report_html(metadata_timestamp, metadatas_candle, folder)
    fileio.dict_write(f'{filesystem_folder}/metadata.json', metadata_timestamp)


def write_timestamp_future_page(end: datetime):
    start_previous = schedule.get_previous_timestamp(end, schedule.CANDLE_START_TIMES)
    start_future = schedule.get_next_timestamp(start_previous, schedule.CANDLE_START_TIMES)
    log(f"Writing timestamp future page start={start_future.isoformat()}")

    metadata_timestamp = {
        "timestamp_start": start_future,
        "timestamp_previous": start_previous
    }

    folder = get_timestamp_folder(start_future)
    filesystem_folder = f"../{folder}"
    os.makedirs(filesystem_folder, exist_ok=True)

    htmlgen.write_report_future_html(metadata_timestamp, folder)


def get_candle_folder(timestamp, symbol) -> str:
    return f"{get_timestamp_folder(timestamp)}/{symbol}"


def get_timestamp_folder(timestamp: datetime) -> str:
    return f"docs/{timestamp.strftime('%Y-%m-%dT%H%M')}"
