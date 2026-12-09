"""Pure OHLC analysis for swing structure, order blocks, and retest signals."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Callable, Literal, Mapping, Optional, Sequence


Trend = Literal["up", "down", "range"]
Direction = Literal["bullish", "bearish"]
Event = Literal["BOS", "CHoCH"]
OrderBlockState = Literal["unmitigated", "mitigated", "invalidated"]
ConfirmationRule = Callable[[Sequence["Candle"], int, "OrderBlock"], bool]


@dataclass(frozen=True)
class AnalysisConfig:
    """Tunable, timeframe-independent parameters for the analysis."""

    fractal_n: int = 2
    atr_period: int = 14
    atr_multiplier: float = 1.5
    order_block_lookback: int = 10
    displacement_window: int = 3
    zone_mode: Literal["range", "body"] = "range"
    mitigation_rule: Literal["wick", "close"] = "wick"
    stop_buffer_atr: float = 0.1

    def __post_init__(self) -> None:
        integer_parameters = (
            self.fractal_n,
            self.atr_period,
            self.order_block_lookback,
            self.displacement_window,
        )
        if any(not isinstance(value, int) or isinstance(value, bool) for value in integer_parameters):
            raise ValueError("fractal_n, ATR period, and lookbacks must be integers")
        if self.fractal_n < 1:
            raise ValueError("fractal_n must be at least 1")
        if self.atr_period < 1:
            raise ValueError("atr_period must be at least 1")
        if self.order_block_lookback < 1 or self.displacement_window < 1:
            raise ValueError("lookback and displacement_window must be at least 1")
        if (
            not math.isfinite(self.atr_multiplier)
            or not math.isfinite(self.stop_buffer_atr)
            or self.atr_multiplier < 0
            or self.stop_buffer_atr < 0
        ):
            raise ValueError("ATR multipliers must be finite and non-negative")
        if self.zone_mode not in ("range", "body"):
            raise ValueError("zone_mode must be 'range' or 'body'")
        if self.mitigation_rule not in ("wick", "close"):
            raise ValueError("mitigation_rule must be 'wick' or 'close'")


@dataclass(frozen=True)
class Candle:
    index: int
    timestamp: Any
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


@dataclass(frozen=True)
class SwingPoint:
    index: int
    timestamp: Any
    price: float


@dataclass(frozen=True)
class StructurePoint:
    index: int
    timestamp: Any
    trend: Trend
    event: Optional[Event] = None
    event_direction: Optional[Direction] = None
    broken_level: Optional[float] = None
    swing_high: Optional[SwingPoint] = None
    swing_low: Optional[SwingPoint] = None


@dataclass(frozen=True)
class OrderBlock:
    type: Direction
    top: float
    bottom: float
    index: int
    timestamp: Any
    state: OrderBlockState
    break_index: int
    break_timestamp: Any


@dataclass(frozen=True)
class TradeSignal:
    direction: Direction
    timestamp: Any
    entry_price: float
    stop_price: float
    order_block: OrderBlock


@dataclass(frozen=True)
class AnalysisResult:
    structure: list[StructurePoint]
    swing_highs: list[SwingPoint]
    swing_lows: list[SwingPoint]
    order_blocks: list[OrderBlock]
    active_order_blocks: list[OrderBlock]
    signals: list[TradeSignal]


@dataclass
class _TrackedOrderBlock:
    type: Direction
    top: float
    bottom: float
    index: int
    timestamp: Any
    state: OrderBlockState
    break_index: int
    break_timestamp: Any

    def snapshot(self) -> OrderBlock:
        return OrderBlock(
            type=self.type,
            top=self.top,
            bottom=self.bottom,
            index=self.index,
            timestamp=self.timestamp,
            state=self.state,
            break_index=self.break_index,
            break_timestamp=self.break_timestamp,
        )


def _read_value(row: Mapping[str, Any], names: tuple[str, ...], default: Any = None) -> Any:
    lowered = {str(key).lower(): value for key, value in row.items()}
    for name in names:
        if name in lowered:
            return lowered[name]
    return default


def _normalize_candles(data: Any) -> list[Candle]:
    """Accept chart-style arrays and dataframe-like values without mutating input."""
    rows: list[tuple[Any, Mapping[str, Any]]] = []
    if hasattr(data, "iterrows") and hasattr(data, "columns"):
        rows = list(data.iterrows())
    else:
        try:
            rows = [(None, row) for row in data]
        except TypeError as exc:
            raise TypeError("candles must be an OHLC mapping sequence or dataframe") from exc

    candles: list[Candle] = []
    for index, (row_timestamp, row) in enumerate(rows):
        if hasattr(row, "to_dict"):
            row = row.to_dict()
        if not isinstance(row, Mapping):
            raise TypeError(f"candle {index} must be a mapping")

        values = (
            _read_value(row, ("open", "o")),
            _read_value(row, ("high", "h")),
            _read_value(row, ("low", "l")),
            _read_value(row, ("close", "c")),
        )
        try:
            open_price, high, low, close = (float(value) for value in values)
            volume = float(_read_value(row, ("volume", "v"), 0) or 0)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"candle {index} has missing or non-numeric OHLC values") from exc

        if not all(math.isfinite(value) for value in (open_price, high, low, close, volume)):
            raise ValueError(f"candle {index} contains a non-finite value")
        if low > min(open_price, close) or high < max(open_price, close) or low > high:
            raise ValueError(f"candle {index} has inconsistent OHLC values")

        timestamp = _read_value(
            row, ("timestamp", "datetime", "date", "time", "t"), row_timestamp
        )
        candles.append(Candle(
            index=index,
            timestamp=index if timestamp is None else timestamp,
            open=open_price,
            high=high,
            low=low,
            close=close,
            volume=volume,
        ))
    return candles


def _find_fractal(
    candles: Sequence[Candle], pivot_index: int, n: int, is_high: bool
) -> bool:
    """A fractal is confirmed only when all N candles on its right have closed."""
    pivot = candles[pivot_index]
    neighbors = list(candles[pivot_index - n:pivot_index])
    neighbors.extend(candles[pivot_index + 1:pivot_index + n + 1])
    if is_high:
        return all(pivot.high > candle.high for candle in neighbors)
    return all(pivot.low < candle.low for candle in neighbors)


def _classify_structure(
    highs: Sequence[SwingPoint], lows: Sequence[SwingPoint]
) -> Trend:
    if len(highs) < 2 or len(lows) < 2:
        return "range"
    higher_high = highs[-1].price > highs[-2].price
    higher_low = lows[-1].price > lows[-2].price
    lower_high = highs[-1].price < highs[-2].price
    lower_low = lows[-1].price < lows[-2].price
    if higher_high and higher_low:
        return "up"
    if lower_high and lower_low:
        return "down"
    return "range"


def _analyze_structure(
    candles: Sequence[Candle], fractal_n: int
) -> tuple[list[StructurePoint], list[SwingPoint], list[SwingPoint]]:
    highs: list[SwingPoint] = []
    lows: list[SwingPoint] = []
    points: list[StructurePoint] = []
    trend: Trend = "range"
    pending_reversal = False
    highs_at_reversal = 0
    lows_at_reversal = 0
    broken_highs: set[int] = set()
    broken_lows: set[int] = set()

    for index, candle in enumerate(candles):
        new_high = None
        new_low = None
        pivot_index = index - fractal_n
        if pivot_index >= fractal_n:
            # The pivot is appended now, not at pivot_index, to avoid look-ahead.
            if _find_fractal(candles, pivot_index, fractal_n, is_high=True):
                pivot = candles[pivot_index]
                new_high = SwingPoint(pivot.index, pivot.timestamp, pivot.high)
                highs.append(new_high)
            if _find_fractal(candles, pivot_index, fractal_n, is_high=False):
                pivot = candles[pivot_index]
                new_low = SwingPoint(pivot.index, pivot.timestamp, pivot.low)
                lows.append(new_low)

        inferred = _classify_structure(highs, lows)
        if pending_reversal:
            # Keep the CHoCH flip until fresh swing points begin to establish structure.
            if len(highs) > highs_at_reversal and len(lows) > lows_at_reversal:
                pending_reversal = False
                trend = inferred
        else:
            trend = inferred

        event: Optional[Event] = None
        event_direction: Optional[Direction] = None
        broken_level = None
        previous_close = candles[index - 1].close if index else None
        latest_high = highs[-1] if highs else None
        latest_low = lows[-1] if lows else None

        # A close crossing the latest confirmed pivot is continuation or reversal,
        # depending on whether it agrees with the trend state before this break.
        bullish_break = (
            latest_high is not None
            and latest_high.index not in broken_highs
            and candle.close > latest_high.price
            and previous_close is not None
            and previous_close <= latest_high.price
        )
        bearish_break = (
            latest_low is not None
            and latest_low.index not in broken_lows
            and candle.close < latest_low.price
            and previous_close is not None
            and previous_close >= latest_low.price
        )

        if bullish_break or bearish_break:
            event_direction = "bullish" if bullish_break else "bearish"
            broken_level = latest_high.price if bullish_break else latest_low.price
            if bullish_break:
                broken_highs.add(latest_high.index)
            else:
                broken_lows.add(latest_low.index)

            if (trend == "up" and event_direction == "bullish") or (
                trend == "down" and event_direction == "bearish"
            ):
                event = "BOS"
            elif (trend == "up" and event_direction == "bearish") or (
                trend == "down" and event_direction == "bullish"
            ):
                event = "CHoCH"
                trend = "up" if event_direction == "bullish" else "down"
                pending_reversal = True
                highs_at_reversal = len(highs)
                lows_at_reversal = len(lows)

        points.append(StructurePoint(
            index=index,
            timestamp=candle.timestamp,
            trend=trend,
            event=event,
            event_direction=event_direction if event else None,
            broken_level=broken_level if event else None,
            swing_high=new_high,
            swing_low=new_low,
        ))
    return points, highs, lows


def analyze_market_structure(
    candles: Any, fractal_n: int = 2
) -> list[StructurePoint]:
    """Return one causal trend/BOS/CHoCH result for each candle."""
    if fractal_n < 1:
        raise ValueError("fractal_n must be at least 1")
    normalized = _normalize_candles(candles)
    return _analyze_structure(normalized, fractal_n)[0]


def _true_range(candles: Sequence[Candle], index: int) -> float:
    candle = candles[index]
    if index == 0:
        return candle.high - candle.low
    previous_close = candles[index - 1].close
    return max(
        candle.high - candle.low,
        abs(candle.high - previous_close),
        abs(candle.low - previous_close),
    )


def _recent_atr(
    candles: Sequence[Candle], index: int, period: int
) -> Optional[float]:
    # Use completed bars strictly before the break candle to avoid diluting
    # the displacement measurement with the impulse being tested.
    start = max(0, index - period)
    ranges = [_true_range(candles, i) for i in range(start, index)]
    return sum(ranges) / len(ranges) if ranges else None


def _find_order_block_candle(
    candles: Sequence[Candle], break_index: int, direction: Direction, lookback: int
) -> Optional[Candle]:
    start = max(0, break_index - lookback)
    for candle in reversed(candles[start:break_index]):
        if direction == "bullish" and candle.close < candle.open:
            return candle
        if direction == "bearish" and candle.close > candle.open:
            return candle
    return None


def _new_order_block(
    candles: Sequence[Candle],
    point: StructurePoint,
    config: AnalysisConfig,
) -> Optional[_TrackedOrderBlock]:
    if point.event is None or point.event_direction is None:
        return None
    origin = _find_order_block_candle(
        candles, point.index, point.event_direction, config.order_block_lookback
    )
    if origin is None:
        return None

    atr = _recent_atr(candles, point.index, config.atr_period)
    if atr is None or atr <= 0:
        return None
    impulse_start = max(origin.index + 1, point.index - config.displacement_window + 1)
    if impulse_start > point.index:
        return None
    # Measure directional close displacement across the configured impulse
    # window; ATR filters breaks that barely move away from the zone.
    impulse_origin_close = candles[impulse_start - 1].close
    displacement = (
        candles[point.index].close - impulse_origin_close
        if point.event_direction == "bullish"
        else impulse_origin_close - candles[point.index].close
    )
    if displacement < atr * config.atr_multiplier:
        return None

    if config.zone_mode == "body":
        top = max(origin.open, origin.close)
        bottom = min(origin.open, origin.close)
    else:
        top, bottom = origin.high, origin.low
    return _TrackedOrderBlock(
        type=point.event_direction,
        top=top,
        bottom=bottom,
        index=origin.index,
        timestamp=origin.timestamp,
        state="unmitigated",
        break_index=point.index,
        break_timestamp=point.timestamp,
    )


def _touches_order_block(
    candle: Candle, order_block: _TrackedOrderBlock, rule: str
) -> bool:
    if rule == "close":
        return order_block.bottom <= candle.close <= order_block.top
    return candle.low <= order_block.top and candle.high >= order_block.bottom


def _invalidates_order_block(
    candle: Candle, order_block: _TrackedOrderBlock
) -> bool:
    # A wick through the far edge can still be a rejection; invalidation needs
    # a close fully beyond the zone.
    if order_block.type == "bullish":
        return candle.close < order_block.bottom
    return candle.close > order_block.top


def _default_confirmation(
    candles: Sequence[Candle], index: int, order_block: OrderBlock
) -> bool:
    candle = candles[index]
    previous = candles[index - 1] if index else None
    body = abs(candle.close - candle.open)
    body_floor = max(body, 1e-12)
    upper_wick = candle.high - max(candle.open, candle.close)
    lower_wick = min(candle.open, candle.close) - candle.low

    if order_block.type == "bullish":
        engulfing = bool(
            previous
            and previous.close < previous.open
            and candle.close > candle.open
            and candle.open <= previous.close
            and candle.close >= previous.open
        )
        rejection = candle.close > candle.open and lower_wick >= 1.5 * body_floor
        return engulfing or rejection or candle.close > order_block.top

    engulfing = bool(
        previous
        and previous.close > previous.open
        and candle.close < candle.open
        and candle.open >= previous.close
        and candle.close <= previous.open
    )
    rejection = candle.close < candle.open and upper_wick >= 1.5 * body_floor
    return engulfing or rejection or candle.close < order_block.bottom


def _analyze_normalized(
    candles: Sequence[Candle],
    config: AnalysisConfig,
    confirmation_rule: Optional[ConfirmationRule],
    emit_signals: bool = True,
) -> AnalysisResult:
    structure, swing_highs, swing_lows = _analyze_structure(candles, config.fractal_n)
    tracked: list[_TrackedOrderBlock] = []
    signals: list[TradeSignal] = []
    seen_origins: set[tuple[int, Direction]] = set()

    for index, candle in enumerate(candles):
        for order_block in tracked:
            if index <= order_block.break_index or order_block.state == "invalidated":
                continue

            # Only the first unmitigated revisit can signal; evaluate its
            # confirmation before changing the OB state to mitigated.
            if emit_signals and order_block.state == "unmitigated" and _touches_order_block(
                candle, order_block, config.mitigation_rule
            ):
                trend_matches = (
                    structure[index].trend == "up"
                    if order_block.type == "bullish"
                    else structure[index].trend == "down"
                )
                snapshot = order_block.snapshot()
                confirmer = confirmation_rule or _default_confirmation
                if (
                    trend_matches
                    and not _invalidates_order_block(candle, order_block)
                    and confirmer(candles, index, snapshot)
                ):
                    atr = _recent_atr(candles, index, config.atr_period) or 0.0
                    buffer = atr * config.stop_buffer_atr
                    signals.append(TradeSignal(
                        direction=order_block.type,
                        timestamp=candle.timestamp,
                        entry_price=(
                            order_block.top
                            if order_block.type == "bullish"
                            else order_block.bottom
                        ),
                        stop_price=(
                            order_block.bottom - buffer
                            if order_block.type == "bullish"
                            else order_block.top + buffer
                        ),
                        order_block=snapshot,
                    ))

            # Mitigation can later become invalidation; invalidation takes
            # precedence if a candle closes completely through the zone.
            if _invalidates_order_block(candle, order_block):
                order_block.state = "invalidated"
            elif order_block.state == "unmitigated" and _touches_order_block(
                candle, order_block, config.mitigation_rule
            ):
                order_block.state = "mitigated"

        point = structure[index]
        new_block = _new_order_block(candles, point, config)
        if new_block is not None:
            origin_key = (new_block.index, new_block.type)
            if origin_key not in seen_origins:
                tracked.append(new_block)
                seen_origins.add(origin_key)

    all_blocks = [block.snapshot() for block in tracked]
    return AnalysisResult(
        structure=structure,
        swing_highs=swing_highs,
        swing_lows=swing_lows,
        order_blocks=all_blocks,
        active_order_blocks=[
            block for block in all_blocks if block.state != "invalidated"
        ],
        signals=signals,
    )


def analyze_ohlc(
    candles: Any,
    config: Optional[AnalysisConfig] = None,
    confirmation_rule: Optional[ConfirmationRule] = None,
) -> AnalysisResult:
    """Run structure, OB lifecycle tracking, and confirmation-based signals."""
    settings = config or AnalysisConfig()
    normalized = _normalize_candles(candles)
    return _analyze_normalized(normalized, settings, confirmation_rule)


def detect_order_blocks(
    candles: Any,
    config: Optional[AnalysisConfig] = None,
) -> list[OrderBlock]:
    """Return detected OBs, including invalidated ones for lifecycle inspection."""
    settings = config or AnalysisConfig()
    normalized = _normalize_candles(candles)
    result = _analyze_normalized(normalized, settings, None, emit_signals=False)
    return result.order_blocks


def generate_signals(
    candles: Any,
    config: Optional[AnalysisConfig] = None,
    confirmation_rule: Optional[ConfirmationRule] = None,
) -> list[TradeSignal]:
    """Generate retest signals; a callback can replace the default confirmation."""
    return analyze_ohlc(candles, config, confirmation_rule).signals
