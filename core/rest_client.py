import json as json_lib
from typing import Any, Optional

import requests

from common.logger import logger


SENSITIVE_KEYS = {"key", "api_key", "token", "authorization", "cookie"}


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: "***" if key.lower() in SENSITIVE_KEYS else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def pretty_json(value: Any) -> str:
    return json_lib.dumps(
        redact(value), indent=4, ensure_ascii=False, default=str
    )


def check_response_json(response: requests.Response) -> None:
    try:
        logger.info("api response json ==>> %s", pretty_json(response.json()))
    except requests.exceptions.JSONDecodeError:
        logger.info("api response text ==>> %s", response.text[:1000])


class RestClient:
    def __init__(self, api_root_url: str, timeout: float = 35):
        self.api_root_url = api_root_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def get(self, url: str, headers: Optional[dict] = None, **kwargs):
        return self.request(url, "GET", headers=headers, **kwargs)

    def post(self, url: str, data=None, json=None,
             headers: Optional[dict] = None, **kwargs):
        return self.request(
            url, "POST", headers=headers, data=data, json_body=json, **kwargs
        )

    def put(self, url: str, data=None, json=None,
            headers: Optional[dict] = None, **kwargs):
        return self.request(
            url, "PUT", headers=headers, data=data, json_body=json, **kwargs
        )

    def delete(self, url: str, json=None,
               headers: Optional[dict] = None, **kwargs):
        return self.request(
            url, "DELETE", headers=headers, json_body=json, **kwargs
        )

    def request(self, url: str, method: str,
                headers: Optional[dict] = None, data=None,
                json_body=None, **kwargs):
        method = method.upper()
        if method not in {"GET", "POST", "PUT", "DELETE"}:
            raise ValueError(f"Unsupported method: {method}")

        full_url = f"{self.api_root_url}/{url.lstrip('/')}"
        timeout = kwargs.pop("timeout", self.timeout)
        response = self.session.request(
            method=method,
            url=full_url,
            headers=headers,
            data=data,
            json=json_body,
            timeout=timeout,
            **kwargs,
        )

        self.request_log(
            url=full_url,
            method=method,
            data=data,
            json_body=json_body,
            params=kwargs.get("params"),
            headers=headers,
            response=response,
        )
        check_response_json(response)
        return response

    def request_log(self, *, url: str, method: str, data=None,
                    json_body=None, params=None, headers=None,
                    response: requests.Response) -> None:
        logger.info("api url     ==>> %s", url)
        logger.info("api method  ==>> %s", method)
        logger.info("status code ==>> %s", response.status_code)
        logger.info("api headers ==>> %s", pretty_json(headers or {}))
        if params:
            logger.info("api params  ==>> %s", pretty_json(params))
        if data:
            logger.info("api data    ==>> %s", pretty_json(data))
        if json_body:
            logger.info("api json    ==>> %s", pretty_json(json_body))

# trello_service = RestClient("https://api.trello.com","***REMOVED***","***REMOVED***")
# trello_service.get("/1/boards/69e433c4d2172cfeca7e3329/lists")





# url = "https://api.trello.com/1/boards/69e433c4d2172cfeca7e3329/lists"
# params = {"key": "***REMOVED***", "token": "***REMOVED***","fields":"name,shortLink"}
#
# res = requests.get(url, params=params)
#
# print(f"這是狀態碼:{res.status_code}")   # 200
# print(json.dumps(res.json(), indent=4, ensure_ascii=False))


