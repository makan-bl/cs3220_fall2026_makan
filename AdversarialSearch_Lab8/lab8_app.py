# Lab 8. Adversarial Search & Games - 5 Misery
# Run locally:   streamlit run lab8_app.py

import pandas as pd
import streamlit as st

from src.algorithms import minimax_search
from src.players import smart_player, random_player
from src.gamerules import gamerules
from src.stateclass import miserystate


game = gamerules()
smart = smart_player(minimax_search)


# one turn as a table row
def makeRow(turn, player, add, state):
    res = f"{player} loses" if game.is_terminal(state) else "Continue"
    return {"Turn": turn, "Player": player, "Move": f"+{add}", "Counter": state.counter, "Result": res}


# winner of a finished game
def getWinner(state):
    return 'X' if state.utility == 1 else 'O'


# plays a full game between two player functions
def autoGame(strategies):
    state = game.initial
    rows = []
    turn = 0
    while not game.is_terminal(state):
        turn += 1
        player = state.to_move
        add = strategies[player](game, state)
        state = game.result(state, add)
        rows.append(makeRow(turn, player, add, state))
    return rows, getWinner(state)


# start a new human game
def newGame(humanSide):
    st.session_state["state"] = game.initial
    st.session_state["rows"] = []
    st.session_state["human"] = humanSide
    smartTurn()


# smart player moves if it is its turn
def smartTurn():
    state = st.session_state["state"]
    if not game.is_terminal(state) and state.to_move != st.session_state["human"]:
        add = smart(game, state)
        player = state.to_move
        state = game.result(state, add)
        st.session_state["rows"].append(makeRow(len(st.session_state["rows"]) + 1, player, add, state))
        st.session_state["state"] = state


# human move, then smart reply
def humanMove(add):
    state = st.session_state["state"]
    player = state.to_move
    state = game.result(state, add)
    st.session_state["rows"].append(makeRow(len(st.session_state["rows"]) + 1, player, add, state))
    st.session_state["state"] = state
    smartTurn()


def showTable(rows):
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


def rulesPart():
    st.header("How the game works")
    st.write("The counter starts at **1**. On each turn a player adds **1, 2 or 3** to it. "
             "The player who makes the counter reach **5 or more loses**. **X** always goes first.")
    st.write("Example from the lab:")
    showTable([
        {"Turn": 1, "Player": "X", "Move": "+2", "Counter": 3, "Result": "Continue"},
        {"Turn": 2, "Player": "O", "Move": "+1", "Counter": 4, "Result": "Continue"},
        {"Turn": 3, "Player": "X", "Move": "+1", "Counter": 5, "Result": "X loses"},
    ])
    st.write("If the counter is **4** on your turn, every move reaches 5, so you lose.")

    st.subheader("What Minimax picks at each counter")
    rows = []
    for counter in range(1, 5):
        value, add = minimax_search(game, miserystate(counter=counter, to_move='X'))
        rows.append({"Counter on your turn": counter,
                     "Minimax move": f"+{add}",
                     "Counter after": counter + add,
                     "Player to move wins?": "Yes" if value == 1 else "No"})
    showTable(rows)
    st.caption("From 1, 2 or 3 the smart player moves the counter to 4. From 4 it has no good move.")


def humanPart():
    st.header("Play against the SmartPlayer")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("New game: I am X (I go first)"):
            newGame('X')
    with col2:
        if st.button("New game: I am O (Smart goes first)"):
            newGame('O')

    if "state" not in st.session_state:
        st.info("Pick a side to start.")
        return

    state = st.session_state["state"]
    st.metric("Counter", state.counter)
    showTable(st.session_state["rows"])

    # game over message
    if game.is_terminal(state):
        winner = getWinner(state)
        if winner == st.session_state["human"]:
            st.success(f"Winner: {winner} - you win!")
        else:
            st.error(f"Winner: {winner} - the SmartPlayer wins.")
        return

    st.write(f"Your turn ({st.session_state['human']}). Pick a move:")
    cols = st.columns(3)
    for i, add in enumerate(game.actions(state)):
        with cols[i]:
            st.button(f"+{add}", key=f"move{add}", on_click=humanMove, args=(add,), use_container_width=True)


def randomPart():
    st.header("SmartPlayer vs RandomPlayer")

    side = st.radio("SmartPlayer plays as:", ["X (goes first)", "O (goes second)"], horizontal=True)
    if side.startswith("X"):
        strategies = dict(X=smart, O=random_player)
        smartSide = 'X'
    else:
        strategies = dict(X=random_player, O=smart)
        smartSide = 'O'

    # one game with every turn
    if st.button("Play one game"):
        rows, winner = autoGame(strategies)
        showTable(rows)
        st.write(f"**Winner: {winner}**")

    # many games for the win count
    num = st.slider("Number of games", 10, 500, 100, step=10)
    if st.button(f"Play {num} games"):
        wins = 0
        for i in range(num):
            rows, winner = autoGame(strategies)
            if winner == smartSide:
                wins += 1
        st.write(f"SmartPlayer won **{wins}** of {num} games ({wins * 100 // num}%).")
        st.bar_chart(pd.DataFrame({"Games": [wins, num - wins]}, index=["SmartPlayer", "RandomPlayer"]))
        if smartSide == 'O':
            st.caption("As O it only loses when the random X starts with +3.")


st.set_page_config(page_title="Lab 8 - 5 Misery", layout="centered")
st.title("Lab 8. 5 Misery Game with Minimax")

page = st.sidebar.radio("Go to", ["How the game works", "Play vs SmartPlayer", "SmartPlayer vs RandomPlayer"])
if page == "How the game works":
    rulesPart()
elif page == "Play vs SmartPlayer":
    humanPart()
else:
    randomPart()
