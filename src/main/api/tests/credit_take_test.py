import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_take_request import CreditTakeRequest
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.configs.constants import DEFAULT_TERM_MONTHS
from src.main.api.models.create_account_response import CreateAccountResponse

class TestTakeCredit:

    @pytest.mark.parametrize(
        "amount, description",
        [
            (5000, "Минимальная сумма кредита"),
            (15000,"Максимальная сумма кредита"),
        ]
    )
    def test_take_credit(self, api_manager: ApiManager,create_credit_user_request: CreateUserRequest, create_credit_user_account: CreateAccountResponse, amount:float, description:str, db_session: Session):
        balance_before = create_credit_user_account.balance

        credit_take_request = CreditTakeRequest(accountId=create_credit_user_account.id, amount=amount,termMonths=DEFAULT_TERM_MONTHS)
        response = api_manager.user_steps.credit_take(create_credit_user_request, credit_take_request)
        credit_id = response.creditId

        assert credit_take_request.amount == response.amount, f"amount: ожидалось {credit_take_request.amount}, фактически {response.amount}"
        assert credit_take_request.accountId == response.id, f"accountId: ожидалось {credit_take_request.accountId}, фактически {response.id}"

        balance_after = response.balance
        assert balance_after == balance_before + amount, f"Баланс account: ожидалось {balance_before + amount}, фактически {balance_after}"

        credit_from_db = Credit.get_credit_by_id(db_session, credit_id)
        assert credit_from_db is not None, f"Кредит  должен быть найден в БД: ожидалось is not None, фактически {credit_from_db}"
        assert credit_from_db.id == credit_id, f"Значение credit_id: ожидалось {credit_id}, фактически {credit_from_db.id}"
        assert credit_from_db.account_id == create_credit_user_account.id, f"Значение account.id: ожидалось {create_credit_user_account.id}, фактически {credit_from_db.account_id}"
        assert credit_from_db.amount == amount, f"Значение amount: ожидалось {amount}, фактически {credit_from_db.amount}"
        assert credit_from_db.balance == -amount, f"Значение amount: ожидалось {-amount}, фактически {credit_from_db.balance}"


        transaction_from_db = Transaction.get_last_by_type_and_to_account(db_session, "credit_issuance", create_credit_user_account.id)
        assert transaction_from_db is not None, 'Транзакция credit_issuance не найдена в БД'
        assert transaction_from_db.amount == amount, f"Значение amount: ожидалось {amount}, фактически {transaction_from_db.amount}"
        assert transaction_from_db.to_account_id == create_credit_user_account.id, f"Значение account.id: ожидалось {create_credit_user_account.id}, фактически {transaction_from_db.to_account_id}"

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

        credit_take_request = CreditTakeRequest(accountId=test_account_id, amount=amount, termMonths=DEFAULT_TERM_MONTHS)
        api_manager.user_steps.credit_take_invalid(create_credit_user_request, credit_take_request, expected_status_code)

        credit_from_db = Credit.get_credit_by_account_id(db_session, real_account.id)
        assert credit_from_db is None, f"Кредит  не должен быть найден в БД: ожидалось None, фактически {credit_from_db}"

    def test_take_credit_forbidden_for_user(self, api_manager: ApiManager, create_user_request: CreateUserRequest, create_user_account: CreateAccountResponse, db_session: Session):
        credit_take_request = CreditTakeRequest(accountId=create_user_account.id, amount=5000, termMonths=DEFAULT_TERM_MONTHS)
        api_manager.user_steps.credit_take_invalid(create_user_request, credit_take_request, 403)

        credit_from_db = Credit.get_credit_by_account_id(db_session, create_user_account.id)
        assert credit_from_db is None, f"Кредит не должен быть найден в БД: ожидалось None, фактически {credit_from_db}"

    def test_cannot_take_second_credit(self, api_manager: ApiManager, create_credit_user_request:CreateUserRequest, create_two_credit_user_accounts: tuple[CreateAccountResponse, CreateAccountResponse], db_session: Session):

        account1, account2 = create_two_credit_user_accounts
        credit_take_request1 = CreditTakeRequest(accountId=account1.id, amount=8000, termMonths=DEFAULT_TERM_MONTHS)

        response1 = api_manager.user_steps.credit_take(create_credit_user_request, credit_take_request1)

        assert credit_take_request1.amount == response1.amount, f"Значение amount: ожидалось {response1.amount}, фактически {credit_take_request1.amount}"
        assert credit_take_request1.accountId == response1.id, f"Значение accountId: ожидалось {response1.id}, фактически {credit_take_request1.accountId}"

        credit_take_request2 = CreditTakeRequest(accountId=account2.id, amount=6000,termMonths=DEFAULT_TERM_MONTHS)
        api_manager.user_steps.credit_take_invalid(create_credit_user_request, credit_take_request2, 404)

        credit_from_db = Credit.get_credit_by_account_id(db_session, account2.id)
        assert credit_from_db is None, f"Кредит не должен быть найден в БД: ожидалось None, фактически {credit_from_db}"
