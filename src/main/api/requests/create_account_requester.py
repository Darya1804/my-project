from http import HTTPStatus

from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.requests.requester import Requester
import requests

class CreateAccountRequester(Requester):
    def send(self, model=None) -> CreateAccountResponse:
        url=f"{self.base_url}/account/create"
        response = requests.post(
            url=url,
            headers=self.headers,
        )
        self.response_spec(response)
        if response.status_code in [HTTPStatus.OK, HTTPStatus.CREATED]:
            return CreateAccountResponse(**response.json())
        return response
