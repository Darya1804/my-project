from src.main.api.configs.config import Config
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.models.base_model import BaseModel
from typing import Optional
from urllib.parse import urlencode
import requests
import allure

from requests import Response
import requests

class CrudRequester(HttpRequester):
    def post(self, model: Optional[BaseModel]) -> Response:
        body = self._model_to_body(model) if model is not None else ""

        with allure.step(f"POST {Config.fetch("backendUrl")}{self.endpoint.value.url}"):
            allure.attach(str(body), "Request body", allure.attachment_type.JSON)

        response = requests.post(
            url=f"{Config.fetch('backendUrl')}{self.endpoint.value.url}",
            headers = self.request_spec,
            json = body,
        )

        allure.attach(
            response.text,
            "Response body",
            allure.attachment_type.JSON,
        )
        self.response_spec(response)
        return response

    def get(self, id: int) -> Response:
        response = requests.get(
            url = f"{Config.fetch("backendUrl")}{self.endpoint.value.url}/{id}",
            headers = self.request_spec
        )
        self.response_spec(response)
        return response

    def delete(self, id: int) -> Response:
        response = requests.delete(
            url = f"{Config.fetch("backendUrl")}{self.endpoint.value.url}/{id}",
            headers = self.request_spec
        )
        self.response_spec(response)
        return response

    def _model_to_body(self, model: BaseModel):
        body = model.model_dump() if model is not None else ""
        return body

