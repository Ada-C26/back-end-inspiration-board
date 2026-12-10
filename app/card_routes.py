from flask import Blueprint, request
from app import db
from app.board import Board
from app.card import Card


bp = Blueprint("cards_bp", __name__)


@bp.get("/boards/<int:board_id>/cards")
def get_all_cards(board_id):
    board = db.session.get(Board, board_id)

    if board is None:
        return {"details": "Board not found"}, 404

    query = db.select(Card).where(Card.board_id == board_id)

    cards = db.session.scalars(query).all()

    return [card.to_dict() for card in cards], 200


@bp.post("/boards/<int:board_id>/cards")
def create_card(board_id):
    board = db.session.get(Board, board_id)

    if board is None:
        return {"details": "Board not found"}, 404

    data = request.get_json(silent=True)

    try:
        card = Card.from_dict(data, board_id)
    except (KeyError, ValueError):
        return {"details": "Invalid data"}, 400

    db.session.add(card)
    db.session.commit()

    return card.to_dict(), 201


@bp.delete("/cards/<int:card_id>")
def delete_card(card_id):
    card = db.session.get(Card, card_id)

    if card is None:
        return {"details": "Card not found"}, 404

    db.session.delete(card)
    db.session.commit()

    return "", 204


@bp.patch("/cards/<int:card_id>/like")
def like_card(card_id):
    card = db.session.get(Card, card_id)

    if card is None:
        return {"details": "Card not found"}, 404

    card.likes_count += 1

    db.session.commit()

    return card.to_dict(), 200
