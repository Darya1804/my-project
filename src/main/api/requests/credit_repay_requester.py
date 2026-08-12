from http import HTTPStatus

from src.main.api.models.credit_repay_response import CreditRepayResponse
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.requests.requester import Requester
import requests


class CreditRepayRequester(Requester):
    def send(self, credit_take_request: CreditRepayRequest) -> CreditRepayResponse:
        url=f"{self.base_url}/credit/repay"
        response = requests.post(
            url=url,
            json=credit_take_request.model_dump(),
            headers=self.headers,
        )
        self.response_spec(response)
        if response.status_code in [HTTPStatus.OK, HTTPStatus.CREATED]:
            return CreditRepayResponse(**response.json())
        return response
