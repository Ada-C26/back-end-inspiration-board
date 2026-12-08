from app import db

class Board(db.Model):
    __tablename__ = 'board'

    board_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    owner = db.Column(db.String(255), nullable=False)

    cards = db.relationship('Card', backref='board', lazy=True)
