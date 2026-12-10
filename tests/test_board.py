from app import db
from app.board import Board


def test_get_all_boards_no_boards(client):
    response = client.get("/boards")
    response_body = response.get_json()

    assert response.status_code == 200
    assert response_body == []


def test_get_all_boards(client):
    new_board = Board(title="Test Board", owner="Test Owner")

    db.session.add(new_board)
    db.session.commit()

    response = client.get("/boards")
    response_body = response.get_json()

    assert response.status_code == 200
    assert len(response_body) == 1
    assert response_body[0]["title"] == "Test Board"
    assert response_body[0]["owner"] == "Test Owner"


def test_create_board(client):
    response = client.post(
        "/boards", json={"title": "Test Board", "owner": "Test Owner"}
    )

    response_body = response.get_json()

    assert response.status_code == 201
    assert response_body["title"] == "Test Board"
    assert response_body["owner"] == "Test Owner"
    assert "board_id" in response_body

    query = db.select(Board)
    boards = db.session.scalars(query).all()

    assert len(boards) == 1


def test_create_board_invalid_title(client):
    response = client.post("/boards", json={"title": "", "owner": "Test Owner"})

    response_body = response.get_json()

    assert response.status_code == 400
    assert response_body["details"] == "Invalid data"

    query = db.select(Board)
    boards = db.session.scalars(query).all()

    assert len(boards) == 0


def test_create_board_invalid_owner(client):
    response = client.post("/boards", json={"title": "Test Board", "owner": ""})

    response_body = response.get_json()

    assert response.status_code == 400
    assert response_body["details"] == "Invalid data"

    query = db.select(Board)
    boards = db.session.scalars(query).all()

    assert len(boards) == 0


def test_create_board_missing_title(client):
    response = client.post("/boards", json={"owner": "Test Owner"})

    response_body = response.get_json()

    assert response.status_code == 400
    assert response_body["details"] == "Invalid data"

    query = db.select(Board)
    boards = db.session.scalars(query).all()

    assert len(boards) == 0


def test_create_board_invalid_data_type(client):
    response = client.post("/boards", json={"title": 123, "owner": "Test Owner"})

    response_body = response.get_json()

    assert response.status_code == 400
    assert response_body["details"] == "Invalid data"

    query = db.select(Board)
    boards = db.session.scalars(query).all()

    assert len(boards) == 0


def test_create_board_title_too_long(client):
    response = client.post("/boards", json={"title": "a" * 256, "owner": "Test Owner"})

    response_body = response.get_json()

    assert response.status_code == 400
    assert response_body["details"] == "Invalid data"

    query = db.select(Board)
    boards = db.session.scalars(query).all()

    assert len(boards) == 0
