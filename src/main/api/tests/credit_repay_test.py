import pytest

from src.main.api.models.credit_take_response import CreditTakeResponse
from src.main.api.models.create_user_request import CreateUserRequest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction


class TestRepayCredit:

    def test_repay_credit(self, api_manager: ApiManager, create_credit_user_request: CreateUserRequest, create_credit: CreditTakeResponse, db_session: Session):
        balance_before = api_manager.user_steps.get_balance(create_credit_user_request, create_credit.id)

        credit_repay_request = CreditRepayRequest(creditId=create_credit.creditId, accountId=create_credit.id, amount=create_credit.amount)
        api_manager.user_steps.credit_repay(create_credit_user_request, credit_repay_request)

        balance_after = api_manager.user_steps.get_balance(create_credit_user_request, create_credit.id)
        assert balance_after == balance_before - create_credit.amount, f"Баланс account: ожидалось {balance_before - create_credit.amount}, фактически {balance_after}"

        credit_from_db = Credit.get_credit_by_id(db_session, create_credit.creditId)
        assert credit_from_db is not None, f"Кредит должен быть найден в БД: ожидалось is not None, фактически {credit_from_db}"
        assert credit_from_db.balance == 0, f"Значение balance: ожидалось 0, фактически {credit_from_db.balance}"

        transaction_from_db = Transaction.get_last_by_credit_id(db_session,  create_credit.creditId, "credit_repayment")
        assert transaction_from_db is not None, f"Транзакция credit_repayment: ожидалось is not None, фактически {transaction_from_db}"
        assert transaction_from_db.amount == create_credit.amount, f"Значение amount: ожидалось {create_credit.amount}, фактически {transaction_from_db.amount}"

    @pytest.mark.parametrize(
        "credit_id, repay_amount, expected_status_code,  description",
        [

            (99999999, 10000, 404, "Кредит не найден"),
            (None,  5000, 422, "Частичное погашение(сумма меньше долга)"),
            (None,  15000, 422, "Сумма превышает остаток долга"),
        ]
    )
    def test_repay_credit_invalid(self, api_manager: ApiManager, create_credit: CreditTakeResponse, credit_id: int, create_credit_user_request: CreateUserRequest, repay_amount: float, expected_status_code: int,  description: str, db_session: Session):

        real_credit_id = create_credit.creditId if credit_id is None else credit_id

        credit_repay_request = CreditRepayRequest(creditId=real_credit_id, accountId=create_credit.id, amount=repay_amount)
        api_manager.user_steps.credit_repay_invalid(create_credit_user_request, credit_repay_request, expected_status_code)

        credit_from_db = Credit.get_credit_by_id(db_session, create_credit.creditId)
        assert credit_from_db is not None,  f"Кредит должен быть найден в БД: ожидалось is not None, фактически {credit_from_db}"
        assert credit_from_db.balance == - create_credit.balance, f"Значение balance: ожидалось {- create_credit.balance}, фактически {credit_from_db.balance}"

    def test_repay_credit_forbidden_for_other_user(self, api_manager: ApiManager, create_credit: CreditTakeResponse, create_credit_user_request: CreateUserRequest, create_user_request: CreateUserRequest, db_session: Session):


        credit_repay_request = CreditRepayRequest(creditId=create_credit.creditId, accountId=create_credit.id, amount=create_credit.amount)
        api_manager.user_steps.credit_repay_invalid(create_user_request, credit_repay_request, 403)

        credit_from_db = Credit.get_credit_by_id(db_session, create_credit.creditId)
        assert credit_from_db is not None, f"Кредит должен быть найден в БД: ожидалось is not None, фактически {credit_from_db}"
        assert credit_from_db.balance == - create_credit.balance, f"Значение balance: ожидалось {- create_credit.balance}, фактически {credit_from_db.balance}"


    def test_repay_credit_twice(self, api_manager: ApiManager, create_credit: CreditTakeResponse, create_credit_user_request: CreateUserRequest, db_session: Session):

        credit_repay_request1 = CreditRepayRequest(creditId=create_credit.creditId, accountId=create_credit.id, amount=create_credit.amount)
        api_manager.user_steps.credit_repay(create_credit_user_request, credit_repay_request1)

        credit_from_db = Credit.get_credit_by_id(db_session, create_credit.creditId)
        assert credit_from_db is not None, f"Кредит должен быть найден в БД: ожидалось is not None, фактически {credit_from_db}"
        assert credit_from_db.balance == 0, f"Значение balance: ожидалось 0, фактически {credit_from_db.balance}"

        credit_repay_request2 = CreditRepayRequest(creditId=create_credit.creditId, accountId=create_credit.id, amount=create_credit.amount)
        api_manager.user_steps.credit_repay_invalid(create_credit_user_request, credit_repay_request2, 422 )

        credit_from_db = Credit.get_credit_by_id(db_session, create_credit.creditId)
        assert credit_from_db is not None, f"Кредит должен быть найден в БД: ожидалось is not None, фактически {credit_from_db}"
        assert credit_from_db.balance == 0, f"Значение balance: ожидалось 0, фактически {credit_from_db.balance}"
