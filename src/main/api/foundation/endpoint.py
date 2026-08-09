from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.login_user_request import LoginUserRequest

from src.main.api.models.login_user_response import LoginUserResponse
from src.main.api.models.base_model import BaseModel

from enum import Enum
from typing import Optional, Type
from dataclasses import dataclass
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse

from src.main.api.models.transactions_request import TransactionsRequest
from src.main.api.models.transactions_response import TransactionsResponse

from src.main.api.models.transfer_account_request import TransferAccountRequest
from src.main.api.models.transfer_account_response import TransferAccountResponse
from src.main.api.models.credit_take_request import CreditTakeRequest
from src.main.api.models.credit_take_response import CreditTakeResponse
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_repay_response import CreditRepayResponse

from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.deposit_account_response import DepositAccountResponse



@dataclass
class EndpointConfiguration:
    url: str
    request_model: Optional[Type[BaseModel]]
    response_model:Optional[Type[BaseModel]]

class Endpoint(Enum):
    ADMIN_CREATE_USER = EndpointConfiguration(
        request_model = CreateUserRequest,
        url="/admin/create",
        response_model = CreateUserResponse
    )
    ADMIN_DELETE_USER = EndpointConfiguration(
        request_model = None,
        url = "/admin/users",
        response_model = None
    )
    LOGIN_USER = EndpointConfiguration(
        request_model = LoginUserRequest,
        url = "/auth/token/login",
        response_model = LoginUserResponse
    )
    CREATE_ACCOUNT = EndpointConfiguration(
        request_model = None,
        url = "/account/create",
        response_model = CreateAccountResponse
    )
    TRANSACTIONS_ACCOUNT = EndpointConfiguration(
        request_model=TransactionsRequest,
        url="/account/transactions",
        response_model=TransactionsResponse
    )

    DEPOSIT_ACCOUNT = EndpointConfiguration(
        request_model=DepositAccountRequest,
        url="/account/deposit",
        response_model=DepositAccountResponse
    )

    TRANSFER_ACCOUNT = EndpointConfiguration(
        request_model=TransferAccountRequest,
        url="/account/transfer",
        response_model=TransferAccountResponse
    )

    CREDIT_TAKE = EndpointConfiguration(
        request_model=CreditTakeRequest,
        url="/credit/request",
        response_model=CreditTakeResponse
    )

    CREDIT_REPAY = EndpointConfiguration(
        request_model=CreditRepayRequest,
        url="/credit/repay",
        response_model=CreditRepayResponse
    )