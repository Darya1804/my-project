import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_take_request import CreditTakeRequest
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit

class TestTakeCredit:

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

        credit_from_db = Credit.get_credit_by_id(db_session, credit_id)
        assert credit_from_db is not None, "Кредит не найден в БД"
        assert credit_from_db.id == credit_id, 'Кредит не создан, id кредита нет в БД'
        assert credit_from_db.account_id == account.id, 'Значение account.id не соответствует значению в БД'
        assert credit_from_db.amount == amount, 'Значение amount не соответствует значению в БД'
        assert credit_from_db.balance == -amount, 'Значение balance не соответствует значению в БД'

        transaction_from_db = Transaction.get_last_by_type_and_to_account(db_session, "credit_issuance", account.id)
        assert transaction_from_db is not None, 'Транзакция credit_issuance не найдена в БД'
        assert transaction_from_db.amount == amount, 'Значение amount не соответствует значению в БД'
        assert transaction_from_db.to_account_id == account.id, 'Значение account_id не соответствует значению в БД'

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

        credit_from_db = Credit.get_credit_by_account_id(db_session, real_account.id)
        assert credit_from_db is None, 'Кредит  создан, ошибка'

    def test_take_credit_forbidden_for_user(self, api_manager: ApiManager, create_user_request: CreateUserRequest, db_session: Session):
        account = api_manager.user_steps.create_account(create_user_request)
        credit_take_request = CreditTakeRequest(accountId=account.id, amount=5000, termMonths=12)
        api_manager.user_steps.credit_take_invalid(create_user_request, credit_take_request, 403)

        credit_from_db = Credit.get_credit_by_account_id(db_session, account.id)
        assert credit_from_db is None, 'Кредит  создан, ошибка'

    def test_cannot_take_second_credit(self, api_manager: ApiManager, create_credit_user_request:CreateUserRequest, db_session: Session):

        account1 = api_manager.user_steps.create_account(create_credit_user_request)
        account2 = api_manager.user_steps.create_account(create_credit_user_request)

        credit_take_request1 = CreditTakeRequest(accountId=account1.id, amount=8000, termMonths=12)

        response1 = api_manager.user_steps.credit_take(create_credit_user_request, credit_take_request1)

        assert credit_take_request1.amount == response1.amount
        assert credit_take_request1.accountId == response1.id

        credit_take_request2 = CreditTakeRequest(accountId=account2.id, amount=6000,termMonths=12)
        api_manager.user_steps.credit_take_invalid(create_credit_user_request, credit_take_request2, 404)

        credit_from_db = Credit.get_credit_by_account_id(db_session, account2.id)
        assert credit_from_db is None, 'Кредит  создан, ошибка'
