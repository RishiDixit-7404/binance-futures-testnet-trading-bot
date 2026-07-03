import argparse
import sys

from bot.client import BinanceClient, BinanceAPIException, BinanceNetworkException
from bot.orders import place_order
from bot.validators import ValidationError


def str_to_upper(val: str) -> str:
    """Helper to convert argparse strings to uppercase for case-insensitive matching."""
    return val.strip().upper()


def main():
    parser = argparse.ArgumentParser(description="Place orders on Binance Futures Testnet (USDT-M)")
    
    parser.add_argument("--symbol", type=str_to_upper, required=True, help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str_to_upper, choices=["BUY", "SELL"], required=True, help="Order side (BUY or SELL)")
    parser.add_argument("--type", type=str_to_upper, choices=["MARKET", "LIMIT"], required=True, help="Order type (MARKET or LIMIT)")
    parser.add_argument("--quantity", type=float, required=True, help="Order quantity")
    parser.add_argument("--price", type=float, required=False, default=None, help="Limit price (required if type is LIMIT)")

    args = parser.parse_args()

    symbol = args.symbol
    side = args.side
    order_type = args.type
    quantity = args.quantity
    price = args.price

    # Validate price requirement before making any requests
    if order_type == "LIMIT" and price is None:
        print("Invalid input: --price is required when --type is LIMIT.", file=sys.stderr)
        sys.exit(1)

    # Print Order Request Summary
    print("\n--- Order Request Summary ---")
    print(f"Symbol:   {symbol}")
    print(f"Side:     {side}")
    print(f"Type:     {order_type}")
    print(f"Quantity: {quantity}")
    if price is not None:
        print(f"Price:    {price}")
    print("-----------------------------\n")

    try:
        # Instantiate client once at the top of the execution flow
        client = BinanceClient()

        # Place the order
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price
        )

        # Success Output
        order_id = response.get("orderId", "N/A")
        status = response.get("status", "UNKNOWN")
        executed_qty = response.get("executedQty", "0")
        avg_price = response.get("avgPrice", "0")

        print("--- Order Response ---")
        print(f"Order ID:     {order_id}")
        print(f"Status:       {status}")
        print(f"Executed Qty: {executed_qty}")
        print(f"Avg Price:    {avg_price}")
        print("----------------------")
        print("✅ Order placed successfully\n")

    except ValidationError as e:
        print(f"Invalid input: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except BinanceAPIException as e:
        print(f"Order failed (API error): {str(e)}", file=sys.stderr)
        sys.exit(1)
    except BinanceNetworkException as e:
        print(f"Order failed (network error): {str(e)}", file=sys.stderr)
        print("Please check your internet connectivity and try again.", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        # Handles missing BINANCE_API_KEY / SECRET or environment setup issues
        print(f"Configuration error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        # Catch-all to prevent raw stack trace dumps to the user
        print(f"An unexpected error occurred: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
