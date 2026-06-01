import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests

from .exceptions import APIError, NetworkError, ValidationError


class BinanceFuturesClient:
    def __init__(
        self,
        base_url,
        api_key,
        api_secret,
        recv_window,
        timeout,
        logger,
    ):
        if not api_key or not api_secret:
            raise ValidationError(
                "BINANCE_API_KEY and BINANCE_API_SECRET are required"
            )

        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.api_secret = api_secret
        self.recv_window = recv_window
        self.timeout = timeout
        self.logger = logger
        self.session = requests.Session()

    def _sign(self, params):
        query = urlencode(params, doseq=True)

        return hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
    def get_account_info(self):
        return self.request(
        "GET",
        "/fapi/v2/account",
        signed=True
    )
    def _log_request(self, method, path, payload):
        self.logger.info(
            "REQUEST | %s %s | payload=%s",
            method.upper(),
            path,
            payload or {},
        )

    def _log_response(self, response):
        self.logger.info(
            "RESPONSE | status=%s",
            response.status_code,
        )

    def _handle_response(self, response):

        self._log_response(response)

        try:
            data = response.json()
        except ValueError:
            raise APIError(
                f"Non-JSON response received: {response.text[:500]}"
            )

        if response.status_code >= 400:

            code = data.get("code", response.status_code)
            msg = data.get("msg", "Unknown Binance error")

            raise APIError(
                f"Binance error {code}: {msg}"
            )

        return data

    def request(
        self,
        method,
        path,
        params=None,
        signed=False,
    ):
        method = method.upper()
        params = dict(params or {})

        url = f"{self.base_url}{path}"

        headers = {}

        if signed:

            params["timestamp"] = int(
                time.time() * 1000
            )

            params["recvWindow"] = self.recv_window

            params["signature"] = self._sign(
                params
            )

            headers["X-MBX-APIKEY"] = (
                self.api_key
            )

        self._log_request(
            method,
            path,
            params,
        )

        start_time = time.perf_counter()

        try:

            if method == "GET":

                response = self.session.get(
                    url,
                    params=params,
                    headers=headers,
                    timeout=self.timeout,
                )

            else:

                headers["Content-Type"] = (
                    "application/x-www-form-urlencoded"
                )

                response = self.session.request(
                    method,
                    url,
                    data=params,
                    headers=headers,
                    timeout=self.timeout,
                )

        except requests.RequestException as exc:

            self.logger.exception(
                "NETWORK ERROR | %s %s | %s",
                method,
                path,
                exc,
            )

            raise NetworkError(
                str(exc)
            ) from exc

        elapsed = round(
            time.perf_counter() - start_time,
            3,
        )

        self.logger.info(
            "REQUEST COMPLETED | %.3fs",
            elapsed,
        )

        return self._handle_response(
            response
        )

    def get_exchange_info(self):
        return self.request(
            "GET",
            "/fapi/v1/exchangeInfo",
            signed=False,
        )

    def create_order(self, params):
        return self.request(
            "POST",
            "/fapi/v1/order",
            params=params,
            signed=True,
        )