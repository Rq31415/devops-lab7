import os

os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "postgres")
os.environ.setdefault("DB_PASSWORD", "postgres")
os.environ.setdefault("DB_PORT", "5432")
os.environ.setdefault("DB_NAME", "test_db")

import pytest
from fastapi.testclient import TestClient
from user_backend.__main__ import app
from user_backend.db.initdb import initdb

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    initdb()


def test_create_user():
    """Создание нового пользователя"""
    new_user = {"name": "Ivan Ivanov", "age": 25, "male": True}
    response = client.post("/api/v1/users/", json=new_user)
    assert response.status_code == 201
    user_id = response.json()
    assert isinstance(user_id, int)
    test_create_user.created_id = user_id


def test_get_existed_user():
    """Получение существующего пользователя"""
    user_id = test_create_user.created_id
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["name"] == "Ivan Ivanov"
    assert data["age"] == 25
    assert data["male"] is True


def test_get_unexisted_user():
    """Получение несуществующего пользователя"""
    response = client.get("/api/v1/users/999999")
    assert response.status_code == 404


def test_get_all_users():
    """Получение списка всех пользователей"""
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


def test_update_user():
    """Обновление данных пользователя"""
    user_id = test_create_user.created_id
    update_data = {"name": "Ivan Updated", "age": 26, "male": True}
    response = client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert response.status_code == 204

    check = client.get(f"/api/v1/users/{user_id}")
    assert check.json()["name"] == "Ivan Updated"
    assert check.json()["age"] == 26


def test_delete_user():
    """Удаление пользователя"""
    user_id = test_create_user.created_id
    response = client.delete("/api/v1/users", params={"user_id": user_id})
    assert response.status_code == 204

    check = client.get(f"/api/v1/users/{user_id}")
    assert check.status_code == 404
