"""
Example: Price Checker Service

This service monitors active trades and closes them when TP/SL conditions are met.
The actual implementation includes additional error handling, logging, and optimization.
"""

import time
from decimal import Decimal
from django.utils import timezone
from webhooks.models import Trade, StrategyTradingState, PriceHistory


class PriceChecker:
    """
    Monitors active trades and executes take profit/stop loss closures.
    Runs continuously, checking trades every few seconds.
    """
    
    def __init__(self):
        self.running = True
        self.check_interval = 2  # Check every 2 seconds
    
    def check_all_trades_sync(self):
        """
        Check all active trades for TP/SL conditions.
        Returns list of updated trades.
        """
        updates = []
        
        # Get all active trades
        active_trades = Trade.objects.filter(status='in_progress')
        
        for trade in active_trades:
            try:
                # Get latest price for the symbol
                latest_price_data = PriceHistory.objects.filter(
                    symbol=trade.symbol
                ).order_by('-timestamp').first()
                
                if not latest_price_data:
                    logger.warning(f"No price data for {trade.symbol}, skipping trade")
                    continue
                
                current_price = latest_price_data.price
                
                # Check if TP/SL conditions are met
                should_close, reason = trade.check_price_conditions(current_price)
                
                if should_close:
                    # Determine final status (win or loss)
                    if reason == 'Take profit reached':
                        new_status = 'win'
                    elif reason == 'Stop loss reached':
                        new_status = 'loss'
                    else:
                        new_status = 'closed'
                    
                    # Update trade status and balance
                    trade.update_status_and_balance(
                        new_status=new_status,
                        current_price=current_price,
                        message=reason
                    )
                    
                    # Unlock strategy
                    StrategyTradingState.set_strategy_in_trade(
                        trade.strategy,
                        False
                    )
                    
                    updates.append({
                        'trade_id': trade.id,
                        'status': new_status,
                        'reason': reason
                    })
                    
                    logger.info(
                        f"Trade {trade.order_id} closed: {reason} "
                        f"(Status: {new_status}, Price: {current_price})"
                    )
                    
            except Exception as e:
                logger.error(f"Error checking trade {trade.id}: {e}")
                continue
        
        return updates
    
    def run_continuous(self):
        """
        Run price checking in a continuous loop.
        This is called by the Django management command.
        """
        logger.info("Price checker started")
        
        while self.running:
            try:
                updates = self.check_all_trades_sync()
                
                if updates:
                    logger.info(f"Processed {len(updates)} trade updates")
                
                # Sleep before next check
                time.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                logger.info("Price checker stopped by user")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Error in price checker loop: {e}")
                time.sleep(self.check_interval)


# Django management command to run the price checker:
# python manage.py price_check

