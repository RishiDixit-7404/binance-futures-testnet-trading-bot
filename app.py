import streamlit as st
from typing import Optional

from bot.client import BinanceClient, BinanceAPIException, BinanceNetworkException
from bot.orders import place_order
from bot.validators import ValidationError


st.set_page_config(page_title="Binance Trading Bot", layout="centered")

@st.cache_resource
def get_client() -> BinanceClient:
    """Instantiate and cache the BinanceClient to avoid recreation on every rerun."""
    try:
        return BinanceClient()
    except Exception as e:
        st.error(f"Failed to initialize Binance Client (check your .env file): {e}")
        st.stop()


def main():
    st.title("Binance Futures Testnet Trading Bot")
    st.caption("This application interacts with the Binance Futures Testnet (demo environment). No real funds are involved.")

    client = get_client()

    # Place order_type outside the form so its change triggers a UI rerun,
    # allowing us to conditionally render the price field inside the form.
    order_type = st.selectbox("Order Type", ["MARKET", "LIMIT"])
    
    with st.form("order_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT").upper()
        side = st.selectbox("Side", ["BUY", "SELL"])
        quantity = st.number_input("Quantity", min_value=0.001, step=0.001, format="%.3f")
        
        price: Optional[float] = None
        if order_type == "LIMIT":
            price = st.number_input("Price", min_value=0.0, step=0.1, format="%.2f")
            
        submitted = st.form_submit_button("Place Order")

    if submitted:
        st.subheader("Order Request Summary")
        st.json({
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "price": price
        })
        
        try:
            with st.spinner("Placing order..."):
                response = place_order(
                    client=client,
                    symbol=symbol,
                    side=side,
                    order_type=order_type,
                    quantity=quantity,
                    price=price
                )
                
            st.success("✅ Order placed successfully")
            
            # Show the specific response fields requested
            st.subheader("Order Response")
            display_response = {
                "orderId": response.get("orderId", "N/A"),
                "status": response.get("status", "UNKNOWN"),
                "executedQty": response.get("executedQty", "0"),
                "avgPrice": response.get("avgPrice", "0")
            }
            st.json(display_response)
            
        except ValidationError as e:
            st.error(f"Invalid input: {e}")
        except BinanceAPIException as e:
            st.error(f"Order failed (API error): {e}")
        except BinanceNetworkException as e:
            st.error(f"Order failed (network error): {e}")
        except ValueError as e:
            st.error(f"Configuration error: {e}")
        except Exception as e:
            st.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
