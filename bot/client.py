import os
import time
import hmac
import hashlib
from typing import Dict, Any, Optional
from urllib.parse import urlencode
import requests
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class BinanceAPIException(Exception):
    """Exception raised for Binance API errors (non-2xx responses)."""
    def __init__(self, status_code: int, error_code: int, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(f"API Error (Status: {status_code}, Code: {error_code}): {message}")


class BinanceNetworkException(Exception):
    """Exception raised for network or connection errors (e.g., timeout, connection refused)."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(f"Network Error: {message}")


class BinanceClient:
    """
    Client for interacting with the Binance Futures Testnet API.
    Handles authentication and signed requests.
    """

    def __init__(self, base_url: str = "https://demo-fapi.binance.com", timeout: int = 10):
        """
        Initializes the BinanceClient.
        
        Args:
            base_url (str): The base URL for the Binance API.
            timeout (int): Timeout for API requests in seconds. Default is 10.
        """
        self.base_url = base_url
        self.timeout = timeout
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET must be set in environment variables.")

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/json"
        })

    def _generate_signature(self, query_string: str) -> str:
        """
        Generates HMAC-SHA256 signature for the request.
        
        Args:
            query_string (str): The query string to sign.
            
        Returns:
            str: The hex digest of the HMAC-SHA256 signature.
        """
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Internal method to build, sign, and send requests.
        
        Args:
            method (str): The HTTP method (GET, POST, etc.).
            endpoint (str): The API endpoint (e.g., /fapi/v1/order).
            params (Optional[Dict[str, Any]]): Query parameters.
            
        Returns:
            Dict[str, Any]: The parsed JSON response.
            
        Raises:
            BinanceNetworkException: If a network/connection error occurs.
            BinanceAPIException: If the API returns a non-2xx response.
        """
        if params is None:
            params = {}

        # Add timestamp required by Binance for signed endpoints
        params["timestamp"] = int(time.time() * 1000)

        # Build query string, ensuring parameters are properly encoded
        # Note: requests library handles encoding, but Binance requires signing the urlencoded string
        query_string = urlencode(params)
        
        # Generate and add signature
        signature = self._generate_signature(query_string)
        query_string += f"&signature={signature}"

        url = f"{self.base_url}{endpoint}?{query_string}"

        try:
            response = self.session.request(method, url, timeout=self.timeout)
        except requests.exceptions.Timeout as e:
            raise BinanceNetworkException(f"Request timed out: {str(e)}") from e
        except requests.exceptions.RequestException as e:
            raise BinanceNetworkException(str(e)) from e

        # Handle API errors
        if not response.ok:
            try:
                error_data = response.json()
                error_code = error_data.get("code", -1)
                error_msg = error_data.get("msg", "Unknown error")
            except ValueError:
                error_code = -1
                error_msg = response.text
                
            raise BinanceAPIException(response.status_code, error_code, error_msg)

        # Parse and return successful response
        try:
            return response.json()
        except ValueError as e:
            raise BinanceAPIException(response.status_code, -1, "Failed to parse JSON response") from e

    def signed_get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Sends a signed GET request to the specified endpoint.
        
        Args:
            endpoint (str): The API endpoint.
            params (Optional[Dict[str, Any]]): Query parameters.
            
        Returns:
            Dict[str, Any]: The parsed JSON response.
        """
        return self._request("GET", endpoint, params)

    def signed_post(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Sends a signed POST request to the specified endpoint.
        
        Args:
            endpoint (str): The API endpoint.
            params (Optional[Dict[str, Any]]): Query parameters.
            
        Returns:
            Dict[str, Any]: The parsed JSON response.
        """
        return self._request("POST", endpoint, params)
