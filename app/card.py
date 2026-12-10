from app import db


class Card(db.Model):
    __tablename__ = "card"

    card_id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(500), nullable=False)
    likes_count = db.Column(db.Integer, default=0)

    board_id = db.Column(db.Integer, db.ForeignKey("board.board_id"), nullable=False)

    def to_dict(self):
        return {
            "card_id": self.card_id,
            "message": self.message,
            "likes_count": self.likes_count,
            "board_id": self.board_id,
        }

    @classmethod
    def from_dict(cls, data, board_id):
        if not isinstance(data, dict):
            raise ValueError("Invalid card data")

        message = data["message"]

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Invalid message")

        if len(message) > 40:
            raise ValueError("Message is too long")

        return cls(message=message, board_id=board_id, likes_count=0)
