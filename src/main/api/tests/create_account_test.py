import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account

@pytest.mark.api
class TestCreateAccount:
    def test_create_account(self, db_session: Session,  api_manager: ApiManager, create_user_request: CreateUserRequest):
        account = api_manager.user_steps.create_account(create_user_request)

        assert account.balance == 0

        account_from_db = Account.get_account_by_id(db_session, account.id)
        assert account_from_db.id == account.id, f"Значение account_id: ожидание {account.id}, фактически {account_from_db.id}"
        assert account_from_db.balance is not None, f"Поле баланса: ожидание is not None, фактически {account_from_db.balance}"
