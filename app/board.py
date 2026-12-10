from app import db


class Board(db.Model):
    __tablename__ = "board"

    board_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    owner = db.Column(db.String(255), nullable=False)

    cards = db.relationship("Card", backref="board", lazy=True)

    def to_dict(self):
        return {"board_id": self.board_id, "title": self.title, "owner": self.owner}

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Invalid board data")

        title = data["title"]
        owner = data["owner"]

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Invalid title")

        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Invalid owner")

        if len(title) > 255:
            raise ValueError("Title is too long")

        if len(owner) > 255:
            raise ValueError("Owner is too long")

        return cls(title=title, owner=owner)
