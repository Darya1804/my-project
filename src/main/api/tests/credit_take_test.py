import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_take_request import CreditTakeRequest
from src.main.api.helpers.db_assert import assert_credit_not_in_db, assert_credit_in_db, assert_credit_transaction_in_db

class TestTCredit:

    @pytest.mark.parametrize(
        "amount, description",
        [
            (5000, "Минимальная сумма кредита"),
            (15000,"Максимальная сумма кредита"),
        ]
    )
    def test_take_credit(self, api_manager: ApiManager,create_credit_user_request:CreateUserRequest, amount:float, description:str, db_session: Session):
        account = api_manager.user_steps.create_account(create_credit_user_request)

        balance_before = api_manager.user_steps.get_balance(create_credit_user_request, account.id)

        credit_take_request = CreditTakeRequest(accountId=account.id, amount=amount,termMonths=12)
        response = api_manager.user_steps.credit_take(create_credit_user_request, credit_take_request)
        credit_id = response.creditId

        assert credit_take_request.amount == response.amount
        assert credit_take_request.accountId == response.id

        balance_after = api_manager.user_steps.get_balance(create_credit_user_request, account.id)
        assert balance_after == balance_before + amount

        assert_credit_in_db(db_session,  account.id, credit_id, - amount, amount)
        assert_credit_transaction_in_db(db_session, account.id, amount)

    @pytest.mark.parametrize(
        "account_id, amount, expected_status_code, description",
        [
            (None, 4000.0, 400, "Минимальная сумма кредита 5000"),
            (None, 16000.0, 400, "Максимальная сумма кредита 15000"),
            (9999999, 7000.0, 404, "Несуществующий счет"),

        ]
    )
    def test_take_credit_invalid(self, api_manager: ApiManager, create_credit_user_request: CreateUserRequest, account_id: int, amount: float,  expected_status_code: int,
                                 description: str, db_session: Session):


        real_account = api_manager.user_steps.create_account(create_credit_user_request)
        if account_id is None:
            test_account_id = real_account.id
        else:
            test_account_id = account_id

        credit_take_request = CreditTakeRequest(accountId=test_account_id, amount=amount, termMonths=12)
        api_manager.user_steps.credit_take_invalid(create_credit_user_request, credit_take_request, expected_status_code)

        assert_credit_not_in_db(db_session, real_account.id)


    def  test_take_credit_forbidden_for_user(self, api_manager: ApiManager, create_user_request: CreateUserRequest, db_session: Session):
        account = api_manager.user_steps.create_account(create_user_request)
        credit_take_request = CreditTakeRequest(accountId=account.id, amount=5000, termMonths=12)
        api_manager.user_steps.credit_take_invalid(create_user_request, credit_take_request, 403)

        assert_credit_not_in_db(db_session, account.id)



    def test_cannot_take_second_credit(self, api_manager: ApiManager, create_credit_user_request:CreateUserRequest, db_session: Session):

        account1 = api_manager.user_steps.create_account(create_credit_user_request)
        account2 = api_manager.user_steps.create_account(create_credit_user_request)

        credit_take_request1 = CreditTakeRequest(accountId=account1.id, amount=8000, termMonths=12)

        response1 = api_manager.user_steps.credit_take(create_credit_user_request, credit_take_request1)

        assert credit_take_request1.amount == response1.amount
        assert credit_take_request1.accountId == response1.id


        credit_take_request2 = CreditTakeRequest(accountId=account2.id, amount=6000,termMonths=12)
        api_manager.user_steps.credit_take_invalid(create_credit_user_request, credit_take_request2, 404)

        assert_credit_not_in_db(db_session, account2.id)
