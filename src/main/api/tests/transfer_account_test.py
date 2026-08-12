import pytest

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from src.main.api.models.deposit_account_response import DepositAccountResponse
from src.main.api.models.transfer_account_request import TransferAccountRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction

class TestTransfer:

    @pytest.mark.parametrize(
        "amount",[10000.0, 500.0]
    )
    def test_transfer_between_own_accounts(self, amount: float, api_manager: ApiManager, create_user_request: CreateUserRequest, create_two_user_accounts: tuple[CreateAccountResponse,CreateAccountResponse], deposit_account: DepositAccountResponse, db_session: Session):

        account1, account2 = create_two_user_accounts

        balance_before_account1 = api_manager.user_steps.get_balance(create_user_request, account1.id)
        balance_before_account2 = api_manager.user_steps.get_balance(create_user_request, account2.id)

        transfer_account_request = TransferAccountRequest(fromAccountId=account1.id, toAccountId=account2.id, amount=amount)
        transfer_account_response = api_manager.user_steps.perform_transfer(create_user_request, transfer_account_request)

        assert transfer_account_request.fromAccountId == transfer_account_response.fromAccountId, f"fromAccountId: ожидалось {transfer_account_request.fromAccountId}, фактически {transfer_account_response.fromAccountId}"
        assert transfer_account_request.toAccountId == transfer_account_response.toAccountId, f"toAccountId: ожидалось {transfer_account_request.toAccountId}, фактически {transfer_account_response.toAccountId}"

        balance_after_account1 = api_manager.user_steps.get_balance(create_user_request, account1.id)
        balance_after_account2 = api_manager.user_steps.get_balance(create_user_request, account2.id)

        assert balance_after_account1 == balance_before_account1 - amount, f"Баланс account1: ожидалось {balance_before_account1 - amount}, фактически {balance_after_account1}"
        assert balance_after_account2 == balance_before_account2 + amount,  f"Баланс account2: ожидалось {balance_before_account2 + amount}, фактически {balance_after_account2}"

        account_from_db = Account.get_account_by_id(db_session, account1.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance ==  balance_after_account1, f"Баланс account1: ожидалось {balance_after_account1}, фактически {account_from_db.balance}"

        account_from_db = Account.get_account_by_id(db_session, account2.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == balance_after_account2, f"Баланс account2: ожидалось {balance_after_account2}, фактически {account_from_db.balance}"

        transaction_from_db = Transaction.get_last_by_type_and_from_account(db_session, "transfer", account1.id)
        assert transaction_from_db is not None, f"Транзакция transfer: ожидалось is not None, факт {transaction_from_db}"
        assert transaction_from_db.amount == amount, f"Значение amount: ожидалось {amount}, фактически {transaction_from_db.amount}"
        assert transaction_from_db.to_account_id == account2.id, f"Значение to_account_id: ожидалось {account2.id}, фактически {transaction_from_db.to_account_id}"

    @pytest.mark.parametrize(
        "amount, expected_status_code, description",
        [
            (12000.0, 400, "Максимальный перевод между счетами 10000.0"),
            (400.0, 400, "Минимальный перевод между счетами 500.0"),
        ]
    )
    def test_transfer_between_own_accounts_invalid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_two_user_accounts: tuple[CreateAccountResponse,CreateAccountResponse], deposit_account_twice: DepositAccountResponse, amount: float, expected_status_code: int, description: str, db_session: Session):

        account1, account2 = create_two_user_accounts

        balance_before_account1 = api_manager.user_steps.get_balance(create_user_request, account1.id)

        transfer_account_request = TransferAccountRequest(fromAccountId=account1.id, toAccountId=account2.id,amount=amount)
        api_manager.user_steps.perform_transfer_invalid(create_user_request, transfer_account_request, expected_status_code)

        account_from_db = Account.get_account_by_id(db_session, account1.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == balance_before_account1, f"Баланс account1: ожидалось {balance_before_account1}, фактически {account_from_db.balance}"

        account_from_db = Account.get_account_by_id(db_session, account2.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == account2.balance, f"Баланс account2: ожидалось {account2.balance}, фактически {account_from_db.balance}"

    def test_transfer_to_nonexistent_account(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_user_account: CreateAccountResponse, deposit_account_twice: DepositAccountResponse, db_session:Session):

        balance_before_account1 = api_manager.user_steps.get_balance(create_user_request, create_user_account.id)

        transfer_account_request = TransferAccountRequest(fromAccountId=create_user_account.id, toAccountId=999999, amount=8000.0)
        api_manager.user_steps.perform_transfer_invalid(create_user_request, transfer_account_request, 404)

        account_from_db = Account.get_account_by_id(db_session, create_user_account.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == balance_before_account1, f"Баланс account1: ожидалось {balance_before_account1}, фактически {account_from_db.balance}"


    def test_transfer_forbidden_for_admin(self, api_manager: ApiManager, create_user_request:CreateUserRequest, create_two_user_accounts: tuple[CreateAccountResponse,CreateAccountResponse], deposit_account: DepositAccountResponse, db_session: Session):  # 403
        account1, account2 = create_two_user_accounts

        balance_before_account1 = api_manager.user_steps.get_balance(create_user_request, account1.id)

        admin = CreateUserRequest(username="admin", password="123456", role="ROLE_ADMIN")

        transfer_account_request = TransferAccountRequest(fromAccountId=account1.id, toAccountId=account2.id, amount=500.0)
        api_manager.user_steps.perform_transfer_invalid(admin,transfer_account_request, 403,)

        account_from_db = Account.get_account_by_id(db_session, account1.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == balance_before_account1, f"Баланс account1: ожидалось {balance_before_account1}, фактически {account_from_db.balance}"
        account_from_db = Account.get_account_by_id(db_session, account2.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == account2.balance, f"Баланс account2: ожидалось {account2.balance}, фактически {account_from_db.balance}"


    def test_transfer_unauthorized(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_two_user_accounts: tuple[CreateAccountResponse,CreateAccountResponse], db_session: Session):
        account1, account2 = create_two_user_accounts

        transfer_account_request = TransferAccountRequest(fromAccountId=account1.id, toAccountId=account2.id, amount=1000.0)
        api_manager.user_steps.perform_transfer_unauthorized(transfer_account_request, 401)

        account_from_db = Account.get_account_by_id(db_session, account1.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == account1.balance, f"Баланс account1: ожидалось {account1.balance}, фактически {account_from_db.balance}"

        account_from_db = Account.get_account_by_id(db_session, account2.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == account2.balance, f"Баланс account2: ожидалось {account2.balance}, фактически {account_from_db.balance}"


    def test_transfer_to_another_user(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_another_user_request: CreateUserRequest, create_user_account: CreateAccountResponse, create_another_user_account: CreateAccountResponse,  deposit_account: DepositAccountResponse, db_session: Session):

        account1 = create_user_account
        account2 = create_another_user_account

        balance_before_account1 = deposit_account.balance
        balance_before_account2 = account2.balance

        transfer_account_request = TransferAccountRequest(fromAccountId=account1.id, toAccountId=account2.id, amount=1000)
        transfer_response = api_manager.user_steps.perform_transfer(create_user_request,transfer_account_request)

        balance_after_account1 = transfer_response.fromAccountIdBalance
        balance_after_account2 = api_manager.user_steps.get_balance(create_another_user_request, account2.id)

        assert balance_after_account1 == balance_before_account1 - transfer_account_request.amount, f"Баланс account1: ожидалось {balance_before_account1 - transfer_account_request.amount}, фактически {balance_after_account1}"
        assert balance_after_account2 == balance_before_account2 + transfer_account_request.amount, f"Баланс account2: ожидалось {balance_before_account2 + transfer_account_request.amount}, фактически {balance_after_account2}"


        account_from_db = Account.get_account_by_id(db_session, account1.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == balance_after_account1, f"Баланс account1: ожидалось {balance_after_account1}, фактически {account_from_db.balance}"


        account_from_db = Account.get_account_by_id(db_session, account2.id)
        assert account_from_db is not None, f" Счет должен быть создан: ожидалось is not None, фактически {account_from_db}"
        assert account_from_db.balance == balance_after_account2, f"Баланс account2: ожидалось {balance_after_account2}, фактически {account_from_db.balance}"


        transaction_from_db = Transaction.get_last_by_type_and_from_account(db_session, "transfer", account1.id)
        assert transaction_from_db is not None, f"Транзакция transfer: ожидалось is not None, факт {transaction_from_db}"
        assert transaction_from_db.amount == transfer_account_request.amount, f"Значение amount: ожидалось {transfer_account_request.amount}, фактически {transaction_from_db.amount}"
        assert transaction_from_db.to_account_id ==  account2.id, f"Значение to_account_id: ожидалось {account2.id}, фактически {transaction_from_db.to_account_id}"

