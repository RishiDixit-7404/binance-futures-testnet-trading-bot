from typing import Optional, Union, Dict, Any

class ValidationError(Exception):
    """Exception raised for validation errors in user input."""
    pass

def _validate_symbol(symbol: Any) -> str:
    """Validates the trading pair symbol."""
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValidationError("Symbol must be a non-empty string.")
    
    symbol_upper = symbol.strip().upper()
    if not symbol_upper.endswith("USDT"):
        raise ValidationError(f"Symbol '{symbol}' must end with 'USDT' (e.g., BTCUSDT).")
    
    return symbol_upper

def _validate_side(side: Any) -> str:
    """Validates the order side (BUY/SELL)."""
    if not isinstance(side, str) or not side.strip():
        raise ValidationError("Side must be a non-empty string.")
    
    side_upper = side.strip().upper()
    if side_upper not in ("BUY", "SELL"):
        raise ValidationError(f"Side must be exactly 'BUY' or 'SELL', got '{side}'.")
    
    return side_upper

def _validate_order_type(order_type: Any) -> str:
    """Validates the order type (MARKET/LIMIT)."""
    if not isinstance(order_type, str) or not order_type.strip():
        raise ValidationError("Order type must be a non-empty string.")
    
    type_upper = order_type.strip().upper()
    if type_upper not in ("MARKET", "LIMIT"):
        raise ValidationError(f"Order type must be exactly 'MARKET' or 'LIMIT', got '{order_type}'.")
    
    return type_upper

def _validate_quantity(quantity: Any) -> float:
    """Validates that the quantity is a positive number."""
    try:
        qty_float = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a numeric value, got '{quantity}'.")
    
    if qty_float <= 0:
        raise ValidationError(f"Quantity must be a positive number, got {qty_float}.")
        
    return qty_float

def _validate_price(price: Any, order_type: str) -> Optional[float]:
    """
    Validates the price based on the order type.
    Price is required for LIMIT and strictly forbidden for MARKET.
    """
    if order_type == "MARKET":
        if price is not None and str(price).strip():
            raise ValidationError("Price must not be provided for MARKET orders.")
        return None
        
    if order_type == "LIMIT":
        if price is None or not str(price).strip():
            raise ValidationError("Price is required for LIMIT orders.")
        
        try:
            price_float = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a numeric value, got '{price}'.")
            
        if price_float <= 0:
            raise ValidationError(f"Price must be a positive number, got {price_float}.")
            
        return price_float

    # Defensive catch-all, though order_type should already be validated
    raise ValidationError(f"Unsupported order type for price validation: {order_type}")


def validate_order_input(symbol: str, side: str, order_type: str, quantity: Union[float, int, str], price: Optional[Union[float, int, str]] = None) -> Dict[str, Any]:
    """
    Validates and normalizes user input for order placement.
    
    Args:
        symbol (str): The trading pair symbol (e.g., 'BTCUSDT').
        side (str): 'BUY' or 'SELL' (case-insensitive).
        order_type (str): 'MARKET' or 'LIMIT' (case-insensitive).
        quantity (Union[float, int, str]): The order quantity (must be positive).
        price (Optional[Union[float, int, str]]): The limit price, required if order_type is LIMIT.
                                                  Must be absent/None if order_type is MARKET.
        
    Returns:
        Dict[str, Any]: A dictionary containing the cleaned and normalized values:
            - symbol (str): Uppercase symbol.
            - side (str): Uppercase side ('BUY' or 'SELL').
            - type (str): Uppercase order type ('MARKET' or 'LIMIT').
            - quantity (float): Quantity parsed as a float.
            - price (Optional[float]): Price parsed as a float, or None.
            
    Raises:
        ValidationError: If any of the inputs fail validation, with a specific error message.
    """
    clean_symbol = _validate_symbol(symbol)
    clean_side = _validate_side(side)
    clean_order_type = _validate_order_type(order_type)
    clean_quantity = _validate_quantity(quantity)
    clean_price = _validate_price(price, clean_order_type)
    
    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_order_type,
        "quantity": clean_quantity,
        "price": clean_price
    }
