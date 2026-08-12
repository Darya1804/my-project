from http import HTTPStatus

from src.main.api.models.transactions_request import TransactionsRequest
from src.main.api.models.transactions_response import TransactionsResponse
from src.main.api.requests.requester import Requester
import requests

class TransactionsRequester(Requester):
    def send(self, transactions_request:TransactionsRequest) -> TransactionsResponse:
        url=f"{self.base_url}/account/transactions/{transactions_request.id}"
        response = requests.get(
            url=url,
            headers=self.headers,
        )
        self.response_spec(response)
        if response.status_code in [HTTPStatus.OK, HTTPStatus.CREATED]:
            return TransactionsResponse(**response.json())
        return response