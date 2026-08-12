from http import HTTPStatus

from src.main.api.models.credit_take_response import CreditTakeResponse
from src.main.api.models.credit_take_request import CreditTakeRequest
from src.main.api.requests.requester import Requester
import requests


class CreditTakeRequester(Requester):
    def send(self, credit_take_request: CreditTakeRequest) -> CreditTakeResponse:
        url=f"{self.base_url}/credit/request"
        response = requests.post(
            url=url,
            json=credit_take_request.model_dump(),
            headers=self.headers,
        )
        self.response_spec(response)
        if response.status_code in [HTTPStatus.OK, HTTPStatus.CREATED]:
            return CreditTakeResponse(**response.json())
        return response
