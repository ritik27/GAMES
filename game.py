import streamlit as st
import random
import plotly.express as px
import time

st.set_page_config(page_title="Game Hub", layout="wide")

# ---------------- GAME SELECTOR ----------------
st.title("🎮 Game Hub")
game_choice = st.radio("Choose Game", ["TIC TAC TOE", "SNAKE EATS"])

# =========================================================
# ================= TIC TAC TOE ============================
# =========================================================

if game_choice == "TIC TAC TOE":

    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(to right, #ff9966, #ff5e62);
    }
    button {
        height: 80px !important;
        width: 80px !important;
        font-size: 28px !important;
        border-radius: 10px !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # -------- SIDEBAR --------
    st.sidebar.title("⚙️ Tic Tac Toe Settings")
    mode = st.sidebar.radio("Player Mode", ["Single Player", "Two Player"])
    player_x = st.sidebar.text_input("Player X Name", "Player X")
    player_o = st.sidebar.text_input(
        "Player O Name",
        "Computer" if mode == "Single Player" else "Player O"
    )

    difficulty = st.sidebar.selectbox(
        "Difficulty", ["Easy", "Medium", "Hard"]
    ) if mode == "Single Player" else None

    # -------- GAME LOGIC --------
    class Game:
        def __init__(self):
            self.board = [""] * 9
            self.current = "X"
            self.winner = None
            self.updated = False

        def play(self, idx):
            if self.board[idx] == "" and not self.winner:
                self.board[idx] = self.current
                if self.check_win(self.current):
                    self.winner = self.current
                elif "" not in self.board:
                    self.winner = "Draw"
                else:
                    self.current = "O" if self.current == "X" else "X"

        def check_win(self, p):
            wins = [
                [0,1,2],[3,4,5],[6,7,8],
                [0,3,6],[1,4,7],[2,5,8],
                [0,4,8],[2,4,6]
            ]
            return any(all(self.board[i] == p for i in combo) for combo in wins)

        def reset(self):
            self.__init__()

    class AI:
        def move(self, game, level):
            empty = [i for i,x in enumerate(game.board) if x == ""]
            return random.choice(empty)

    # -------- INIT --------
    if "ttt_game" not in st.session_state:
        st.session_state.ttt_game = Game()
    if "ttt_score" not in st.session_state:
        st.session_state.ttt_score = {"X":0,"O":0,"Draw":0}
    if "ai" not in st.session_state:
        st.session_state.ai = AI()

    game = st.session_state.ttt_game

    st.header("🎮 TIC TAC TOE")

    col1, col2 = st.columns([2,1])

    # -------- BOARD --------
    with col1:
        for row in range(3):
            cols = st.columns(3)
            for col in range(3):
                idx = row*3 + col
                label = game.board[idx] if game.board[idx] else " "

                if cols[col].button(label, key=f"ttt_{idx}"):
                    if game.board[idx] == "" and not game.winner:
                        game.play(idx)

                        if mode=="Single Player" and game.current=="O" and not game.winner:
                            ai_move = st.session_state.ai.move(game, difficulty)
                            game.play(ai_move)

                        st.rerun()

    # -------- INFO --------
    with col2:
        if game.winner and not game.updated:
            st.session_state.ttt_score[game.winner] += 1
            game.updated = True

        if game.winner:
            if game.winner == "X":
                st.success(f"🏆 {player_x} Wins!")
            elif game.winner == "O":
                st.success(f"🏆 {player_o} Wins!")
            else:
                st.warning("Draw!")
        else:
            turn_name = player_x if game.current=="X" else player_o
            st.info(f"Turn: {turn_name}")

        fig = px.pie(
            names=[player_x, player_o, "Draw"],
            values=[
                st.session_state.ttt_score["X"],
                st.session_state.ttt_score["O"],
                st.session_state.ttt_score["Draw"]
            ],
            hole=0.4,
            title="Score Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    if st.button("🔄 Reset Game"):
        game.reset()
        st.rerun()

# =========================================================
# ================= SNAKE EATS =============================
# =========================================================

if game_choice == "SNAKE EATS":

    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(to right, #2193b0, #6dd5ed);
    }
    </style>
    """, unsafe_allow_html=True)

    # -------- SIDEBAR --------
    st.sidebar.title("⚙️ Snake Settings")
    difficulty = st.sidebar.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    stone_count = {"Easy":5, "Medium":10, "Hard":15}[difficulty]

    grid_size = 8

    # -------- INIT --------
    if "snake" not in st.session_state:
        st.session_state.snake = [(4,4)]
        st.session_state.food = (random.randint(0,7), random.randint(0,7))
        st.session_state.stones = [
            (random.randint(0,7), random.randint(0,7)) 
            for _ in range(stone_count)
        ]
        st.session_state.game_over = False
        st.session_state.start_time = time.time()
        st.session_state.fruits = 0

    st.header("🐍 Snake Eats")

    # -------- TIMER --------
    elapsed = time.time() - st.session_state.start_time
    remaining = max(60 - int(elapsed), 0)

    st.metric("⏱ Time Left", f"{remaining} sec")

    if remaining == 0:
        st.session_state.game_over = True

    # -------- CONTROLS --------
    col1, col2, col3, col4 = st.columns(4)

    move = None
    if col1.button("⬆"): move = "UP"
    if col2.button("⬇"): move = "DOWN"
    if col3.button("⬅"): move = "LEFT"
    if col4.button("➡"): move = "RIGHT"

    # -------- MOVE --------
    if move and not st.session_state.game_over:
        x,y = st.session_state.snake[0]

        if move == "UP": new_head = (x-1,y)
        elif move == "DOWN": new_head = (x+1,y)
        elif move == "LEFT": new_head = (x,y-1)
        else: new_head = (x,y+1)

        if not (0 <= new_head[0] < grid_size and 0 <= new_head[1] < grid_size):
            st.session_state.game_over = True

        elif new_head in st.session_state.stones:
            st.session_state.game_over = True

        else:
            st.session_state.snake.insert(0, new_head)

            if new_head == st.session_state.food:
                st.session_state.food = (random.randint(0,7), random.randint(0,7))
                st.session_state.fruits += 1
                st.session_state.stones.append(
                    (random.randint(0,7), random.randint(0,7))
                )
            else:
                st.session_state.snake.pop()

    # -------- GRID --------
    for i in range(grid_size):
        cols = st.columns(grid_size)
        for j in range(grid_size):

            if (i,j) == st.session_state.snake[0]:
                symbol = "🐍"
            elif (i,j) in st.session_state.snake:
                symbol = "🟢"
            elif (i,j) == st.session_state.food:
                symbol = "🍎"
            elif (i,j) in st.session_state.stones:
                symbol = "🪨"
            else:
                symbol = "⬜"

            cols[j].markdown(
                f"<h4 style='text-align:center'>{symbol}</h4>",
                unsafe_allow_html=True
            )

    # -------- STATUS TABLE --------
    st.markdown("### 📊 Game Summary")

    st.markdown(f"""
    <div style="
        background-color:#ffffff;
        padding:15px;
        border-radius:10px;
        text-align:center;
        font-size:20px;
        font-weight:bold;
        color:#333;
    ">
        🍎 Fruits Eaten in 1 Minute: <span style="color:green;">{st.session_state.fruits}</span>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.game_over:
        st.error("💀 Game Over or Time Up!")

    # -------- RESET --------
    if st.button("🔄 Restart Snake"):
        st.session_state.snake = [(4,4)]
        st.session_state.food = (random.randint(0,7), random.randint(0,7))
        st.session_state.stones = [
            (random.randint(0,7), random.randint(0,7)) 
            for _ in range(stone_count)
        ]
        st.session_state.game_over = False
        st.session_state.start_time = time.time()
        st.session_state.fruits = 0
        st.rerun()