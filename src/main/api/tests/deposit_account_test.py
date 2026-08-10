import pytest

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction

class TestDeposit:
    def test_deposit_valid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, db_session: Session):
        amount = 1001.5
        account = api_manager.user_steps.create_account(create_user_request)

        balance_before = api_manager.user_steps.get_balance(create_user_request, account.id)

        deposit_account_request = DepositAccountRequest(accountId=account.id, amount=amount)
        deposit_account_response = api_manager.user_steps.perform_deposit(create_user_request, deposit_account_request)

        assert deposit_account_request.accountId == deposit_account_response.id, f"accountId: ожидалось {deposit_account_request.accountId}, фактически {deposit_account_response.id}"

        balance_after = api_manager.user_steps.get_balance(create_user_request, account.id)
        assert balance_after == balance_before + amount, f"Значение amount: ожидалось {balance_before + amount}, фактически {balance_after}"

        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None, 'Счет не найден в БД'
        assert account_from_db.balance == balance_after, f"Баланс account1: ожидалось {balance_after}, фактически {account_from_db.balance}"

        transaction_from_db = Transaction.get_last_by_type_and_to_account(db_session, "deposit", account.id)
        assert transaction_from_db is not None, 'Транзакция deposit не найдена в БД'
        assert transaction_from_db.amount == amount, f"Значение amount: ожидалось {amount}, фактически {transaction_from_db.amount}"
        assert transaction_from_db.to_account_id == account.id, f"Значение account.id: ожидалось {account.id}, фактически {transaction_from_db.to_account_id}"

    @pytest.mark.parametrize(
        "account_id, amount, expected_status_code",
        [
            (None, 700, 400),
            (None, 10000, 400),
            (99999999, 1000, 404),
        ]
    )
    def test_deposit_invalid(self, api_manager:ApiManager, create_user_request:CreateUserRequest, account_id:int, amount:float, expected_status_code:int, db_session: Session):
        account = api_manager.user_steps.create_account(create_user_request)
        balance_before = account.balance

        real_account_id = account.id
        if account_id is None:
            test_account_id = real_account_id
        else:
            test_account_id = account_id

        deposit_account_request = DepositAccountRequest(accountId=test_account_id, amount=amount)
        api_manager.user_steps.deposit_invalid(create_user_request, deposit_account_request, expected_status_code)

        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db is not None, 'Счет не найден в БД'
        assert account_from_db.balance == balance_before, f"Баланс account: ожидалось {balance_before}, фактически {account_from_db.balance}"


