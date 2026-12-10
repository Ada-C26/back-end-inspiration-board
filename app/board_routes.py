from flask import Blueprint, request
from app import db
from app.board import Board


bp = Blueprint("boards_bp", __name__, url_prefix="/boards")


@bp.get("")
def get_all_boards():
    query = db.select(Board)

    boards = db.session.scalars(query).all()

    return [board.to_dict() for board in boards], 200


@bp.post("")
def create_board():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"details": "Invalid data"}, 400

    try:
        board = Board.from_dict(data)
    except (KeyError, ValueError):
        return {"details": "Invalid data"}, 400

    db.session.add(board)
    db.session.commit()

    return board.to_dict(), 201
