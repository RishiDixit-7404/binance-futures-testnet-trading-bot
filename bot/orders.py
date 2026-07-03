from typing import Optional, Union, Dict, Any
from bot.client import BinanceClient, BinanceAPIException, BinanceNetworkException
from bot.validators import validate_order_input, ValidationError
from bot.logging_config import setup_logger

logger = setup_logger("orders")

def place_order(client: BinanceClient, symbol: str, side: str, order_type: str, quantity: Union[float, int, str], price: Optional[Union[float, int, str]] = None) -> Dict[str, Any]:
    """
    Validates input and places an order on the Binance Futures Testnet.
    
    Args:
        client (BinanceClient): An initialized instance of BinanceClient.
        symbol (str): The trading pair symbol (e.g., 'BTCUSDT').
        side (str): 'BUY' or 'SELL'.
        order_type (str): 'MARKET' or 'LIMIT'.
        quantity (Union[float, int, str]): The order quantity.
        price (Optional[Union[float, int, str]]): The limit price, required if order_type is LIMIT.
        
    Returns:
        Dict[str, Any]: The raw JSON response dictionary from the Binance API upon success.
        
    Raises:
        ValidationError: If the input parameters fail validation.
        BinanceNetworkException: If a network or connection error occurs during the API call.
        BinanceAPIException: If the Binance API returns a non-2xx response.
    """
    # 1. Validation
    try:
        validated_data = validate_order_input(symbol, side, order_type, quantity, price)
    except ValidationError as e:
        logger.error(f"Validation failed: {str(e)}")
        raise

    # Extract cleaned values
    clean_symbol = validated_data["symbol"]
    clean_side = validated_data["side"]
    clean_type = validated_data["type"]
    clean_quantity = validated_data["quantity"]
    clean_price = validated_data["price"]

    # 2. Log outgoing request
    logger.info(f"Placing {clean_type} order for {clean_symbol} | Side: {clean_side} | Qty: {clean_quantity} | Price: {clean_price}")

    # 3. Build API parameters
    params: Dict[str, Any] = {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_type,
        "quantity": clean_quantity,
    }

    if clean_type == "LIMIT":
        params["price"] = clean_price
        params["timeInForce"] = "GTC"

    # 4. Execute API call
    try:
        response = client.signed_post("/fapi/v1/order", params=params)
    except (BinanceAPIException, BinanceNetworkException) as e:
        logger.error(f"Order placement failed: {str(e)}")
        raise

    # 5. Log success response
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "UNKNOWN")
    executed_qty = response.get("executedQty", "0")
    avg_price = response.get("avgPrice", "0")

    logger.info(f"Order Success | ID: {order_id} | Status: {status} | Executed: {executed_qty} | AvgPrice: {avg_price}")

    return response
