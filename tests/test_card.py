from app import db
from app.board import Board
from app.card import Card


def test_get_cards_empty(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    # Act
    response = client.get(f"/boards/{board.board_id}/cards")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_cards(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Never give up!", board_id=board.board_id, likes_count=0)
    db.session.add(card)
    db.session.commit()

    # Act
    response = client.get(f"/boards/{board.board_id}/cards")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == [card.to_dict()]


def test_get_cards_board_not_found(client):
    # Act
    response = client.get("/boards/999/cards")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {"details": "Board not found"}


def test_create_card(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards", json={"message": "Never give up!"}
    )

    # Assert
    assert response.status_code == 201

    response_body = response.get_json()

    assert response_body["message"] == "Never give up!"
    assert response_body["likes_count"] == 0
    assert response_body["board_id"] == board.board_id

    card = db.session.get(Card, response_body["card_id"])

    assert card is not None
    assert card.message == "Never give up!"


def test_create_card_invalid_message(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    # Act
    response = client.post(f"/boards/{board.board_id}/cards", json={"message": ""})

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {"details": "Invalid data"}

    cards = db.session.scalars(db.select(Card)).all()

    assert len(cards) == 0


def test_create_card_missing_message(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    # Act
    response = client.post(f"/boards/{board.board_id}/cards", json={})

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {"details": "Invalid data"}


def test_create_card_board_not_found(client):
    # Act
    response = client.post("/boards/999/cards", json={"message": "Never give up!"})

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {"details": "Board not found"}


def test_create_card_message_too_long(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards", json={"message": "a" * 41}
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {"details": "Invalid data"}


def test_delete_card(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Never give up!", board_id=board.board_id, likes_count=0)
    db.session.add(card)
    db.session.commit()

    card_id = card.card_id

    # Act
    response = client.delete(f"/cards/{card_id}")

    # Assert
    assert response.status_code == 204
    assert db.session.get(Card, card_id) is None


def test_delete_card_not_found(client):
    # Act
    response = client.delete("/cards/999")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {"details": "Card not found"}


def test_like_card(client):
    # Arrange
    board = Board(title="Test Board", owner="Test Owner")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Never give up!", board_id=board.board_id, likes_count=0)
    db.session.add(card)
    db.session.commit()

    # Act
    response = client.patch(f"/cards/{card.card_id}/like")

    # Assert
    assert response.status_code == 200
    assert response.get_json()["likes_count"] == 1

    db.session.refresh(card)

    assert card.likes_count == 1


def test_like_card_not_found(client):
    # Act
    response = client.patch("/cards/999/like")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {"details": "Card not found"}
