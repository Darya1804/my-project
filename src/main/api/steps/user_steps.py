from src.main.api.foundation.endpoint import Endpoint
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.models.transactions_request import TransactionsRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.models.transfer_account_request import TransferAccountRequest
from src.main.api.models.credit_take_request  import CreditTakeRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest


class UserSteps(BaseSteps):
    def create_account(self, create_user_request: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_created()
        ).post()

        return response

    def perform_transaction(self, create_user_request: CreateUserRequest, transactions_request: TransactionsRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.TRANSACTIONS_ACCOUNT,
            ResponseSpecs.request_ok()
        ).get(transactions_request.id)

        return response

    def get_balance(self, create_user_request: CreateUserRequest,  account_id: int):
        transactions_request = TransactionsRequest(id=account_id)
        account_info = self.perform_transaction(create_user_request, transactions_request)
        return account_info.balance


    def perform_deposit(self, create_user_request: CreateUserRequest, deposit_account_request: DepositAccountRequest):
        response = ValidateCrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.DEPOSIT_ACCOUNT,
        ResponseSpecs.request_ok()
    ).post(deposit_account_request)
        return response

    def deposit_invalid(self, create_user_request: CreateUserRequest, deposit_account_request: DepositAccountRequest, expected_status_code: int):
        CrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.DEPOSIT_ACCOUNT,
        ResponseSpecs.request_status(expected_status_code),
    ).post(deposit_account_request)


    def credit_take (self, create_user_request: CreateUserRequest, credit_take_request: CreditTakeRequest):
        response = ValidateCrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.CREDIT_TAKE,
        ResponseSpecs.request_created(),
    ).post(credit_take_request)
        return response

    def credit_take_invalid (self, create_user_request: CreateUserRequest, credit_take_request: CreditTakeRequest, expected_status_code: int):
        CrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.CREDIT_TAKE,
        ResponseSpecs.request_status(expected_status_code),
    ).post(credit_take_request)

    def credit_repay (self, create_user_request: CreateUserRequest, credit_repay_request: CreditRepayRequest):
        response = ValidateCrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.CREDIT_REPAY,
        ResponseSpecs.request_ok(),
    ).post(credit_repay_request)
        return response

    def credit_repay_invalid (self, create_user_request: CreateUserRequest, credit_repay_request: CreditRepayRequest, expected_status_code: int):
        CrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.CREDIT_REPAY,
        ResponseSpecs.request_status(expected_status_code),
    ).post(credit_repay_request)

    def perform_transfer (self, create_user_request: CreateUserRequest, transfer_account_request: TransferAccountRequest):
        response = ValidateCrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.TRANSFER_ACCOUNT,
        ResponseSpecs.request_ok(),
    ).post(transfer_account_request)
        return response

    def perform_transfer_invalid (self, create_user_request: CreateUserRequest, transfer_account_request: TransferAccountRequest, expected_status_code: int):
        CrudRequester(
        RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
        Endpoint.TRANSFER_ACCOUNT,
        ResponseSpecs.request_status(expected_status_code),
    ).post(transfer_account_request)

    def perform_transfer_unauthorized(self, transfer_account_request, expected_status_code: int):
        CrudRequester(
            RequestSpecs.unauth_headers(),
            Endpoint.TRANSFER_ACCOUNT,
            ResponseSpecs.request_status(expected_status_code),
        ).post(transfer_account_request)

