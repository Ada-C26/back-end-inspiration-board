from app import db

class Card(db.Model):
    __tablename__ = 'card'

    card_id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(500), nullable=False)
    likes_count = db.Column(db.Integer, default=0)

    board_id = db.Column(
        db.Integer,
        db.ForeignKey('board.board_id'),
        nullable=False
    )
