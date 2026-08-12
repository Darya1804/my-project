from src.main.api.models.login_user_request import LoginUserRequest
import requests
from src.main.api.models.login_user_response import LoginUserResponse
from src.main.api.configs.config import Config
class RequestSpecs:
    BASE_URL = "http://localhost:4111/api"

    @staticmethod
    def base_headers():
        return {
            "Content-Type": "application/json",
            "accept": "application/json",
        }

    @staticmethod
    def auth_headers(username: str, password: str):
        request = LoginUserRequest(username=username, password=password)
        response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=request.model_dump(),
            headers = RequestSpecs.base_headers()
        )
        if response.status_code == 200:
            response_data = LoginUserResponse(**response.json())
            return RequestSpecs.auth_headers_by_token(response_data.token)
        raise Exception("Failed to login")


    @staticmethod
    def auth_headers_by_token(token: str):
        headers = RequestSpecs.base_headers()
        headers["Authorization"] = f"Bearer {token}"
        return headers


    @staticmethod
    def unauth_headers():
        return RequestSpecs.base_headers()