#
# Find signals
#
from pandas import DataFrame


def find_signals(df: DataFrame) -> DataFrame:
    df = df.copy()
    df_prev = df.shift()

    # long
    rsi_crossing_sma_up = ((df['rsi'] > df['rsi_sma']) & (df_prev['rsi'] <= df_prev['rsi_sma'])).to_numpy()
    close_crossing_ema20_up = ((df['close'] > df['ema20']) & (df_prev['close'] <= df_prev['ema20'])).to_numpy()
    ema5_crossing_ema20_up = ((df['ema5'] > df['ema20']) & (df_prev['ema5'] <= df_prev['ema20'])).to_numpy()

    # short
    rsi_crossing_sma_down = ((df['rsi'] < df['rsi_sma']) & (df_prev['rsi'] >= df_prev['rsi_sma'])).to_numpy()
    close_crossing_ema20_down = ((df['close'] < df['ema20']) & (df_prev['close'] >= df_prev['ema20'])).to_numpy()
    ema5_crossing_ema20_down = ((df['ema5'] < df['ema20']) & (df_prev['ema5'] >= df_prev['ema20'])).to_numpy()

    signal_long_values = [''] * len(df)
    signal_short_values = [''] * len(df)

    # Finde Signale
    rsi_crossed_sma_up = False
    price_crossed_ema20_up = False
    ema5_crossed_ema20_up = False
    rsi_crossed_sma_down = False
    price_crossed_ema20_down = False
    ema5_crossed_ema20_down = False

    for i in range(len(df)):
        signal_long = []
        if not rsi_crossed_sma_up:
            rsi_crossed_sma_up = rsi_crossing_sma_up[i]
            if rsi_crossed_sma_up:
                signal_long.append('1')
        if not price_crossed_ema20_up:
            price_crossed_ema20_up = close_crossing_ema20_up[i]
            if price_crossed_ema20_up:
                signal_long.append('2')
        if not ema5_crossed_ema20_up:
            ema5_crossed_ema20_up = ema5_crossing_ema20_up[i]
            if ema5_crossed_ema20_up:
                signal_long.append('3')

        signal_short = []
        if not rsi_crossed_sma_down:
            rsi_crossed_sma_down = rsi_crossing_sma_down[i]
            if rsi_crossed_sma_down:
                signal_short.append('1')
        if not price_crossed_ema20_down:
            price_crossed_ema20_down = close_crossing_ema20_down[i]
            if price_crossed_ema20_down:
                signal_short.append('2')
        if not ema5_crossed_ema20_down:
            ema5_crossed_ema20_down = ema5_crossing_ema20_down[i]
            if ema5_crossed_ema20_down:
                signal_short.append('3')

        if '1' in signal_short or '3' in signal_short:
            rsi_crossed_sma_up = False
            price_crossed_ema20_up = False
            ema5_crossed_ema20_up = False
        if '1' in signal_long or '3' in signal_long:
            rsi_crossed_sma_down = False
            price_crossed_ema20_down = False
            ema5_crossed_ema20_down = False

        if rsi_crossed_sma_up and price_crossed_ema20_up and ema5_crossed_ema20_up:
            signal_long.append('L')
            rsi_crossed_sma_up = False
            price_crossed_ema20_up = False
            ema5_crossed_ema20_up = False
        if rsi_crossed_sma_down and price_crossed_ema20_down and ema5_crossed_ema20_down:
            signal_short.append('S')
            rsi_crossed_sma_down = False
            price_crossed_ema20_down = False
            ema5_crossed_ema20_down = False

        if signal_long:
            signal_long_values[i] = '<br>'.join(signal_long)
        if signal_short:
            signal_short_values[i] = '<br>'.join(signal_short)

    df['signal_long'] = signal_long_values
    df['signal_short'] = signal_short_values
    return df
