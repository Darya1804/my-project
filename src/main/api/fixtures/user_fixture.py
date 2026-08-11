import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_take_request import CreditTakeRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.configs.constants import DEFAULT_TERM_MONTHS

@pytest.fixture
def create_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def create_another_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def create_credit_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_CREDIT_SECRET"
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def create_credit(api_manager, create_credit_user_request):
    amount = 10000.0
    account = api_manager.user_steps.create_account(create_credit_user_request)
    return api_manager.user_steps.credit_take(create_credit_user_request, CreditTakeRequest(accountId=account.id, amount=amount, termMonths=DEFAULT_TERM_MONTHS),
                                                )

@pytest.fixture
def create_credit_user_account(api_manager, create_credit_user_request):
    return api_manager.user_steps.create_account(create_credit_user_request)

@pytest.fixture
def create_user_account(api_manager, create_user_request):
    return api_manager.user_steps.create_account(create_user_request)

@pytest.fixture
def create_another_user_account(api_manager, create_another_user_request):
    return api_manager.user_steps.create_account(create_another_user_request)

@pytest.fixture
def create_two_credit_user_accounts(api_manager, create_credit_user_request) -> tuple[CreateAccountResponse, CreateAccountResponse]:
    account1 = api_manager.user_steps.create_account(create_credit_user_request)
    account2 = api_manager.user_steps.create_account(create_credit_user_request)
    return account1, account2

@pytest.fixture
def create_two_user_accounts(api_manager, create_user_request) -> tuple[CreateAccountResponse, CreateAccountResponse]:
    account1 = api_manager.user_steps.create_account(create_user_request)
    account2 = api_manager.user_steps.create_account(create_user_request)
    return account1, account2

@pytest.fixture
def deposit_account_twice(api_manager, create_user_request, create_two_user_accounts):
    account1, account2 = create_two_user_accounts
    response = None
    for _ in range(2):
        deposit_request=DepositAccountRequest(accountId=account1.id, amount=9000)
        response = api_manager.user_steps.perform_deposit(create_user_request, deposit_request)
    return response

@pytest.fixture
def deposit_account(api_manager, create_user_request, create_user_account):
    deposit_request=DepositAccountRequest(accountId=create_user_account.id, amount=9000)
    return api_manager.user_steps.perform_deposit(create_user_request, deposit_request)