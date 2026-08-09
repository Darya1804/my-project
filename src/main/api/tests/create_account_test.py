import pytest
from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.helpers.db_assert import assert_account_balance_in_db

@pytest.mark.api
class TestCreateAccount:
    def test_create_account(self, db_session: Session,  api_manager: ApiManager, create_user_request: CreateUserRequest):
        account = api_manager.user_steps.create_account(create_user_request)

        assert account.balance == 0

        assert_account_balance_in_db(db_session, account.id, account.balance)
