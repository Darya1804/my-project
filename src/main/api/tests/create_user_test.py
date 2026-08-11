import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.crud.user_crud import UserCrudDb as User

@pytest.mark.api
class TestCreateUser:
    @pytest.mark.parametrize(
        "create_user_request",
        [RandomModelGenerator.generate(CreateUserRequest)],
    )
    def test_create_user_valid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, db_session: Session):

        response = api_manager.admin_steps.create_user(create_user_request = create_user_request)

        assert create_user_request.username == response.username, f"Значение username: ожидалось {create_user_request.username}, факт {response.username}"
        assert create_user_request.role == response.role, f"Значение role: ожидалось {create_user_request.role}, факт {response.role}"

        user_from_db = User.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None, f"Значение username: ожидалось is not None, факт {user_from_db}"
        assert user_from_db.username == create_user_request.username,  f"Значение username: ожидалось {create_user_request.username}, факт {user_from_db.username}"


    @pytest.mark.parametrize(
        "username, password",
        [
            ("абв", "Pas!sw0rd"),
            ("ab", "Pas!sw0rd"),
            ("abv!", "Pas!sw0rd"),
            ("Maxx1", "Pas!sw0rд"),
            ("Maxx2", "Pas!sw0"),
            ("Maxx3", "pas!sw0rd"),
            ("Maxx4", "PAS!SW0RD"),
            ("Maxx5", "passw0rd"),
            ("Maxx6", "pas!swrd"),
        ]
    )
    def test_create_user_invalid(self, db_session: Session, username: str, password:str, api_manager: ApiManager):
        create_user_request = CreateUserRequest(username=username, password=password, role="ROLE_USER")
        api_manager.admin_steps.create_invalid_user(create_user_request)

        user_from_db = User.get_user_by_username(db_session, username)
        assert user_from_db is  None, f"Значение username: ожидалось is not None, факт {user_from_db}"
