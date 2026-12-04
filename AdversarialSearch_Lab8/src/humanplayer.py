# asks you for a move
def human_player(game, state):
    moves = game.actions(state)
    # keep asking until the move is legal
    while True:
        answer = input(f"Counter is {state.counter}. Your move {moves}: ").strip()
        if answer.isdigit() and int(answer) in moves:
            return int(answer)
        print("That is not a legal move, try again.")
