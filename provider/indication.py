import numpy as np
import pandas as pd
from pandas import DataFrame, Series


def analyze(df: DataFrame) -> DataFrame:
    ema5 = ema(df["close"], 5)
    ema20 = ema(df["close"], 20)
    rsi_values = rsi(df["close"])
    rsi_sma = sma(rsi_values, 14)
    ema30_high = ema(df["high"], 30)
    ema30_low = ema(df["low"], 30)

    indicators = DataFrame({
        "ema5": ema5,
        "ema20": ema20,
        "rsi": rsi_values,
        "rsi_sma": rsi_sma,
        "ema30_high": ema30_high,
        "ema30_low": ema30_low,
        "hl_band": hl_band(df["close"], ema30_high, ema30_low),
        "ema_cross": ema_cross(ema5, ema20),
    }, index=df.index)

    result = pd.concat([df, indicators], axis=1)
    result.attrs = df.attrs.copy()
    return result


def sma(column: Series, n: int) -> Series:
    return column.rolling(n).mean()


def ema(column: Series, n: int) -> Series:
    return column.ewm(span=n, adjust=False).mean()


def rsi(column: Series) -> Series:
    #
    # Calculate RSI (>=200 Datenpunkte notwendig)
    #

    change = column.diff()
    gain = change.mask(change < 0, 0.0)
    loss = -change.mask(change > 0, -0.0)

    def rma(col, n):
        return col.ewm(alpha=1 / n, min_periods=n, adjust=False).mean()

    avg_gain = rma(gain, 14)
    avg_loss = rma(loss, 14)
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def hl_band(close: Series, ema30_high: Series, ema30_low: Series) -> Series:
    return Series(
        np.select(
            [
                close > ema30_high,
                close < ema30_low,
            ],
            [
                "up",
                "down"
            ],
            default="sideways",
        ),
        index=close.index,
    )


def ema_cross(ema5: Series, ema20: Series) -> Series:
    return Series(
        np.where(ema5 > ema20, "up", "down"),
        index=ema5.index,
    )
