import numpy as np
from pandas import DataFrame, Series


def analyze(df: DataFrame) -> DataFrame:
    df = df.copy()
    df['ema5'] = ema(df['close'], 5)
    df['ema20'] = ema(df['close'], 20)
    df['rsi'] = rsi(df['close'])
    df['rsi_sma'] = sma(df['rsi'], 14)
    df['ema30_high'] = ema(df['high'], 30)
    df['ema30_low'] = ema(df['low'], 30)
    df['hl_band'] = hl_band(df)
    df['ema_cross'] = ema_cross(df)
    return df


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


def hl_band(df: DataFrame) -> Series:
    return Series(
        np.select(
            [
                df["close"] > df["ema30_high"],
                df["close"] < df["ema30_low"],
            ],
            [
                "up",
                "down"
            ],
            default="sideways",
        ),
        index=df.index,
    )


def ema_cross(df: DataFrame) -> Series:
    return Series(
        np.where(df["ema5"] > df["ema20"], "up", "down"),
        index=df.index,
    )
