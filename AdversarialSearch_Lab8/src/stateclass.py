class miserystate:

    # counter, whose turn, and score for X
    def __init__(self, counter=1, to_move='X', utility=0):
        self.counter = counter
        self.to_move = to_move
        self.utility = utility

    # how the state prints
    def __repr__(self):
        return f"state(counter={self.counter}, to_move={self.to_move})"
