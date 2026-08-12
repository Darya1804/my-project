import pytest

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction


class TestDeposit:
    def test_deposit_valid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_user_account: CreateAccountResponse, db_session: Session):
        balance_before = create_user_account.balance

        deposit_account_request = DepositAccountRequest(accountId=create_user_account.id, amount=1000)
        deposit_account_response = api_manager.user_steps.perform_deposit(create_user_request, deposit_account_request)

        assert deposit_account_request.accountId == deposit_account_response.id, f"accountId: ожидалось {deposit_account_request.accountId}, фактически {deposit_account_response.id}"
        assert deposit_account_response.balance == balance_before + deposit_account_request.amount, f"Баланс account: ожидалось {balance_before + deposit_account_request.amount}, фактически {deposit_account_response.balance}"

        account_from_db = Account.get_account_by_id(db_session, create_user_account.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == deposit_account_response.balance, f"Баланс account1: ожидалось {deposit_account_response.balance}, фактически {account_from_db.balance}"

        transaction_from_db = Transaction.get_last_by_type_and_to_account(db_session, "deposit", create_user_account.id)
        assert transaction_from_db is not None, f" Транзакция deposit: ожидалось is not None, фактически {transaction_from_db}"
        assert transaction_from_db.amount == deposit_account_response.balance, f"Баланс account: ожидалось {deposit_account_response.balance}, фактически {transaction_from_db.amount}"
        assert transaction_from_db.to_account_id == create_user_account.id, f"Значение account.id: ожидалось {create_user_account.id}, фактически {transaction_from_db.to_account_id}"

    @pytest.mark.parametrize(
        "account_id, amount, expected_status_code",
        [
            (None, 700, 400),
            (None, 10000, 400),
            (99999999, 1000, 404),
        ]
    )
    def test_deposit_invalid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_user_account: CreateAccountResponse, account_id: int, amount: float, expected_status_code: int, db_session: Session):
        balance_before = create_user_account.balance

        real_account_id = create_user_account.id
        if account_id is None:
            test_account_id = real_account_id
        else:
            test_account_id = account_id

        deposit_account_request = DepositAccountRequest(accountId=test_account_id, amount=amount)
        api_manager.user_steps.deposit_invalid(create_user_request, deposit_account_request, expected_status_code)

        account_from_db = Account.get_account_by_id(db_session, create_user_account.id)
        assert account_from_db is not None, f"Счет должен быть создан: ожидание is not None, факт {account_from_db}"
        assert account_from_db.balance == balance_before, f"Баланс account: ожидалось {balance_before}, фактически {account_from_db.balance}"


