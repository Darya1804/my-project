import pytest

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_account_request import DepositAccountRequest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.helpers.db_assert import assert_account_balance_in_db, assert_deposit_transaction_in_db


class TestDeposit:
    def test_deposit_valid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, db_session: Session):
        amount = 1001.5
        account = api_manager.user_steps.create_account(create_user_request)

        balance_before = api_manager.user_steps.get_balance(create_user_request, account.id)

        deposit_account_request = DepositAccountRequest(accountId=account.id, amount=amount)
        deposit_account_response = api_manager.user_steps.perform_deposit(create_user_request, deposit_account_request)
        assert deposit_account_request.accountId == deposit_account_response.id

        balance_after = api_manager.user_steps.get_balance(create_user_request, account.id)
        assert balance_after == balance_before + amount

        assert_account_balance_in_db(db_session, account.id, balance_after)
        assert_deposit_transaction_in_db(db_session, account.id, amount)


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

        assert_account_balance_in_db(db_session,account.id, balance_before)