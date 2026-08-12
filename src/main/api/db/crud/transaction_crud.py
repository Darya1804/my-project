from sqlalchemy.orm import Session
from src.main.api.db.models.transaction_table import Transaction

class TransactionCrudDb:
    @staticmethod
    def get_last_by_type_and_to_account(db_session:Session, transaction_type: str, to_account_id: int) -> Transaction | None:
        return (db_session.query(Transaction).filter_by(transaction_type=transaction_type, to_account_id=to_account_id).order_by(Transaction.id.desc()).first())

    @staticmethod
    def get_last_by_type_and_from_account(db_session:Session, transaction_type: str, from_account_id: int) -> Transaction | None:
        return (db_session.query(Transaction).filter_by(transaction_type=transaction_type,  from_account_id= from_account_id).order_by(Transaction.id.desc()).first())


    @staticmethod
    def get_last_by_credit_id(db_session: Session, credit_id:int, transaction_type: str) -> Transaction | None:
        return (db_session.query(Transaction).filter_by(credit_id=credit_id, transaction_type=transaction_type).order_by(Transaction.id.desc()).first())



