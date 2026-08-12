from requests import Response
from http import HTTPStatus

class ResponseSpecs:
    @staticmethod
    def request_ok():
        return ResponseSpecs.request_status(HTTPStatus.OK)

    @staticmethod
    def request_created():
        return ResponseSpecs.request_status(HTTPStatus.CREATED)

    @staticmethod
    def request_bad():
        return ResponseSpecs.request_status(HTTPStatus.BAD_REQUEST)

    @staticmethod
    def request_not_found():
        return ResponseSpecs.request_status(HTTPStatus.NOT_FOUND)

    @staticmethod
    def request_unprocessable():
        return ResponseSpecs.request_status(HTTPStatus.UNPROCESSABLE_ENTITY)

    @staticmethod
    def request_status(status_code: int):
        def confirm(response: Response):
            assert response.status_code == status_code, response.text

        return confirm