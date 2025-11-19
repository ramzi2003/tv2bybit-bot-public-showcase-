# Pine Script Strategies

This directory contains example Pine Script strategies that can be used with the trading bot.

## Overview

The trading bot supports multiple independent Pine Script strategies, each with its own webhook endpoint and balance tracking.

## Strategy Types

### 1. EMA Trend Strategy
- **Type**: Trend Following
- **Indicators**: EMA 20, 50, 100
- **Market**: Trending markets
- **Webhook**: `/api/v1/strategy/ema-trend/`

### 2. Support/Resistance Strategy
- **Type**: Range Trading
- **Indicators**: Support/Resistance levels
- **Market**: Ranging/Consolidation markets
- **Webhook**: `/api/v1/strategy/support-resistance/`

### 3. Momentum Strategy
- **Type**: Momentum Trading
- **Indicators**: MACD, RSI
- **Market**: Trending markets with momentum
- **Webhook**: `/api/v1/strategy/momentum/`

### 4. Mean Reversion Strategy
- **Type**: Mean Reversion
- **Indicators**: Bollinger Bands, RSI
- **Market**: Ranging markets
- **Webhook**: `/api/v1/strategy/mean-reversion/`

### 5. Scalping Strategy
- **Type**: Scalping
- **Indicators**: Fast EMA crossover, Volume
- **Market**: Both trending and ranging
- **Webhook**: `/api/v1/strategy/scalping/`

## Webhook Payload Format

All strategies use the same webhook payload format:

```json
{
    "strategy": "EMA_Trend",
    "symbol": "SOLUSDT",
    "side": "BUY",
    "price": "100.50",
    "user_email": "your@email.com",
    "order_id": "EMA_Trend-1234567890",
    "take_profit": "102.00",
    "stop_loss": "99.00",
    "quantity": "10.5"
}
```

### Required Fields
- `strategy`: Strategy name
- `symbol`: Trading pair (e.g., "SOLUSDT")
- `side`: "BUY" or "SELL"
- `price`: Entry price
- `user_email`: User email for balance tracking

### Optional Fields
- `order_id`: Unique order identifier (auto-generated if not provided)
- `take_profit`: Take profit price
- `stop_loss`: Stop loss price
- `quantity`: Trade quantity (auto-calculated if not provided)

## Setup Instructions

1. **Create Pine Script Strategy**
   - Write your strategy in Pine Script
   - Add webhook alert conditions

2. **Configure TradingView Alert**
   - Set alert condition to trigger on strategy signals
   - Configure webhook URL: `https://your-domain.com/api/v1/strategy/{strategy-name}/`
   - Set alert message to JSON format above

3. **Test the Integration**
   - Create a test alert in TradingView
   - Verify webhook is received by backend
   - Check trade is created in dashboard

## Strategy Configuration

Each strategy can have different risk parameters:

- **Risk Percentage**: Default 1% of balance per trade
- **Max Leverage**: Strategy-specific (default 10x)
- **Maintenance Margin Rate**: Strategy-specific
- **Liquidation Buffer**: Safety margin (default 0.2%)

## Best Practices

1. **Test Strategies First**: Use paper trading or small positions initially
2. **Monitor Performance**: Track each strategy's performance separately
3. **Risk Management**: Never risk more than you can afford to lose
4. **Strategy Locking**: Only one trade per strategy at a time
5. **Balance Tracking**: Each strategy maintains its own balance

## Example Pine Script Alert Message

```javascript
// Pine Script alert message
{
    "strategy": "{{strategy.name}}",
    "symbol": "{{ticker}}",
    "side": "{{strategy.order.action}}",
    "price": "{{close}}",
    "user_email": "your@email.com",
    "take_profit": "{{strategy.order.take_profit}}",
    "stop_loss": "{{strategy.order.stop_loss}}"
}
```

## Notes

- Strategies run independently
- Each strategy has its own balance and performance tracking
- Strategy locking prevents multiple simultaneous trades
- Automatic leverage calculation based on stop-loss distance
- Fees are automatically deducted from P&L

---

**Disclaimer**: Trading involves risk. This documentation is for educational purposes only.

