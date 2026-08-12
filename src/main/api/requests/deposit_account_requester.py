from http import HTTPStatus

from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.requests.requester import Requester
import requests

class DepositAccountRequester(Requester):
    def send(self, deposit_account_request: DepositAccountRequest) -> DepositAccountResponse:
        url=f"{self.base_url}/account/deposit"
        response = requests.post(
            url=url,
            headers=self.headers,
            json=deposit_account_request.model_dump(),
        )
        self.response_spec(response)
        if response.status_code in [HTTPStatus.OK, HTTPStatus.CREATED]:
            return DepositAccountResponse(**response.json())
        return response