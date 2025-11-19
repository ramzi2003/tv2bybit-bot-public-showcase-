"""
Example: Trade Model

This shows the core Trade model structure.
The actual implementation includes additional fields, methods, and relationships.
"""

from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal, ROUND_DOWN
from django.utils import timezone
from django.db import transaction


class Trade(models.Model):
    """
    Represents a trading position.
    Tracks all trade details from creation to completion.
    """
    
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('win', 'Win'),
        ('loss', 'Loss'),
        ('closed', 'Closed'),
    ]
    
    # Basic trade information
    symbol = models.CharField(max_length=20)  # e.g., "SOLUSDT"
    side = models.CharField(max_length=4)  # "BUY" or "SELL"
    price = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        validators=[MinValueValidator(0)]
    )
    quantity = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        validators=[MinValueValidator(0)]
    )
    
    # Trade identification
    order_id = models.CharField(max_length=100, unique=True)
    strategy = models.CharField(max_length=50)  # Strategy name
    
    # Risk management
    leverage = models.PositiveIntegerField(default=1)
    risk_amount = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        null=True
    )
    r_multiple = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True
    )
    
    # Exit conditions
    take_profit = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        null=True,
        blank=True
    )
    stop_loss = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        null=True,
        blank=True
    )
    
    # Status tracking
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='in_progress'
    )
    
    # Relationships
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='trades'
    )
    strategy_balance = models.ForeignKey(
        'webhooks.StrategyBalance',
        on_delete=models.SET_NULL,
        null=True,
        related_name='trades'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def check_price_conditions(self, current_price: Decimal) -> tuple[bool, str]:
        """
        Check if current price meets TP/SL conditions.
        
        Returns:
            (should_close: bool, reason: str)
        """
        if self.side == 'BUY':
            # Long position
            if self.take_profit and current_price >= self.take_profit:
                return True, 'Take profit reached'
            if self.stop_loss and current_price <= self.stop_loss:
                return True, 'Stop loss reached'
        else:
            # Short position
            if self.take_profit and current_price <= self.take_profit:
                return True, 'Take profit reached'
            if self.stop_loss and current_price >= self.stop_loss:
                return True, 'Stop loss reached'
        
        return False, None
    
    def update_status_and_balance(
        self,
        new_status: str,
        current_price: Decimal,
        message: str
    ) -> None:
        """
        Update trade status and adjust strategy balance.
        Handles P&L calculation and fee deduction.
        """
        with transaction.atomic():
            old_status = self.status
            self.status = new_status
            self.save(update_fields=['status'])
            
            # Update balance on WIN/LOSS
            if new_status in ['win', 'loss'] and self.strategy_balance:
                # Calculate fees (simplified - actual implementation is more detailed)
                notional_value = self.quantity * self.price
                TAKER_FEE_RATE = Decimal('0.0006')  # 0.06%
                entry_fee = (notional_value * TAKER_FEE_RATE).quantize(
                    Decimal('0.00000001'), rounding=ROUND_DOWN
                )
                exit_fee = (notional_value * TAKER_FEE_RATE).quantize(
                    Decimal('0.00000001'), rounding=ROUND_DOWN
                )
                
                if new_status == 'win' and self.r_multiple:
                    # Win: P&L = (risk_amount * r_multiple) - fees
                    gross_gain = self.risk_amount * self.r_multiple
                    net_gain = gross_gain - entry_fee - exit_fee
                    self.strategy_balance.update_balance(
                        net_gain,
                        f"WIN - Trade {self.order_id}"
                    )
                elif new_status == 'loss':
                    # Loss: P&L = -risk_amount - fees
                    total_loss = self.risk_amount + entry_fee + exit_fee
                    self.strategy_balance.update_balance(
                        -total_loss,
                        f"LOSS - Trade {self.order_id}"
                    )
    
    def __str__(self):
        return f"{self.symbol} {self.side} {self.quantity} @ {self.price}"
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['strategy']),
            models.Index(fields=['created_at']),
        ]

