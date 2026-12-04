from src.gameClass import Game
from src.stateclass import miserystate


class gamerules(Game):

    # starting state, X goes first
    def __init__(self, start=1, losenum=5):
        self.losenum = losenum
        self.initial = miserystate(counter=start, to_move='X', utility=0)

    # legal moves
    def actions(self, state):
        if self.is_terminal(state):
            return []
        return [1, 2, 3]

    # new state after a move
    def result(self, state, add):
        player = state.to_move
        nxtplayer = 'O' if player == 'X' else 'X'
        nxtcounter = state.counter + add

        # whoever reaches losenum loses
        if nxtcounter >= self.losenum:
            utility = -1 if player == 'X' else 1
        else:
            utility = 0

        return miserystate(counter=nxtcounter, to_move=nxtplayer, utility=utility)

    # score for the given player
    def utility(self, state, player):
        return state.utility if player == 'X' else -state.utility

    # game over check
    def is_terminal(self, state):
        return state.counter >= self.losenum

    def display(self, state):
        print(state)


# plays one full game
def miseryplay(game, strategies, choice=True):
    state = game.initial
    turn = 0
    if choice:
        print(f"Counter starts at {state.counter}")
        print(f"{'Turn':<6}{'Player':<8}{'Move':<6}{'Counter':<9}Result")

    # take turns until someone loses
    while not game.is_terminal(state):
        turn += 1
        player = state.to_move
        add = strategies[player](game, state)
        state = game.result(state, add)

        # print the turn
        if choice:
            res = f"{player} loses" if game.is_terminal(state) else "Continue"
            print(f"{turn:<6}{player:<8}{'+' + str(add):<6}{state.counter:<9}{res}")

    winner = 'X' if state.utility == 1 else 'O'
    if choice:
        print(f"Winner: {winner}")
    return state
