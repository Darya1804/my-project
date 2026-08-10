from sqlalchemy.orm import Session
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.user_crud import UserCrudDb as User
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction

# def assert_user_in_db(db_session: Session, username: str):
#     user_from_db = User.get_user_by_username(db_session, username)
#     assert user_from_db is not None, 'Пользователь не найден в БД'
#     assert user_from_db.username == username, 'Созданного пользователя нет в БД'
#
# def assert_user_not_in_db(db_session: Session, username: str):
#     user_from_db = User.get_user_by_username(db_session, username)
#     assert user_from_db is  None, 'Пользователь создан, ошибка'
#
# def assert_account_balance_in_db(db_session: Session, account_id: int, expected_balance: float):
#     account_from_db = Account.get_account_by_id(db_session, account_id)
#     assert account_from_db is not None, 'Счет не найден в БД'
#     assert account_from_db.balance == expected_balance, 'Значение баланса должно соответствовать балансу в БД'


def assert_credit_in_db(db_session: Session, account_id: int, credit_id: int, expected_balance: float, amount: float):
    credit_from_db = Credit.get_credit_by_id(db_session, credit_id)
    assert credit_from_db is not None, "Кредит не найден в БД"
    assert credit_from_db.id == credit_id, 'Кредит не создан, id кредита нет в БД'
    assert credit_from_db.account_id == account_id, 'Значение account.id не соответствует значению в БД'
    assert credit_from_db.amount == amount, 'Значение amount не соответствует значению в БД'
    assert credit_from_db.balance == expected_balance, 'Значение balance не соответствует значению в БД'


def assert_credit_not_in_db(db_session: Session, account_id: int):
    credit_from_db = Credit.get_credit_by_account_id(db_session, account_id)
    assert credit_from_db is None, 'Кредит  создан, ошибка'

# def assert_credit_repay_in_db(db_session: Session, credit_id: int, expected_balance: float):
#     credit_from_db = Credit.get_credit_by_id(db_session, credit_id)
#     assert credit_from_db is not None, 'Кредит не найден в БД'
#     assert credit_from_db.balance == expected_balance, 'Баланс должен быть равен балансу в БД'

def assert_deposit_transaction_in_db(db_session: Session, account_id: int, amount: float):
    transaction_from_db = Transaction.get_last_by_type_and_to_account(db_session, "deposit", account_id)
    assert transaction_from_db is not None, 'Транзакция deposit не найдена в БД'
    assert transaction_from_db.amount == amount, 'Значение amount не соответствует значению в БД'
    assert transaction_from_db.to_account_id == account_id, 'Значение account.id не соответствует значению в БД'

def assert_transfer_transaction_in_db(db_session: Session, from_account_id: int, to_account_id:int, amount: float):
    transaction_from_db = Transaction.get_last_by_type_and_from_account(db_session, "transfer", from_account_id)
    assert transaction_from_db is not None, 'Транзакция transfer не найдена в БД'
    assert transaction_from_db.amount == amount, 'Значение amount не соответствует значению в БД'
    assert transaction_from_db.to_account_id == to_account_id, 'Значение account.id не соответствует значению в БД'

# def assert_credit_repay_transaction_in_db(db_session: Session, credit_id: int, amount: float):
#     transaction_from_db = Transaction.get_last_by_credit_id(db_session, credit_id, "credit_repayment")
#     assert transaction_from_db is not None, 'Транзакция credit_repayment не найдена в БД'
#     assert transaction_from_db.amount == amount, 'Значение amount не соответствует значению в БД'

def assert_credit_transaction_in_db(db_session: Session, account_id: int, amount: float):
    transaction_from_db = Transaction.get_last_by_type_and_to_account(db_session,  "credit_issuance", account_id)
    assert transaction_from_db is not None, 'Транзакция credit_issuance не найдена в БД'
    assert transaction_from_db.amount == amount, 'Значение amount не соответствует значению в БД'
    assert transaction_from_db.to_account_id == account_id, 'Значение account_id не соответствует значению в БД'

