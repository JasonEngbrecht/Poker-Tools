"""
Poker Equity Practice App - Main Streamlit Application
"""
import streamlit as st
from game_logic import GameState
from database import save_game, get_game_history
import pandas as pd
import warnings

# Suppress the ScriptRunContext warning (harmless warning during import)
warnings.filterwarnings("ignore", message=".*missing ScriptRunContext.*")

# Page configuration for mobile-friendly design
st.set_page_config(
    page_title="Poker Equity Practice",
    page_icon="♠️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for mobile optimization
st.markdown("""
    <style>
    /* Mobile-friendly styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Large buttons for mobile */
    .stButton > button {
        width: 100%;
        height: 3rem;
        font-size: 1.1rem;
    }
    
    /* Large number input */
    .stNumberInput > div > div > input {
        font-size: 1.2rem;
        height: 3rem;
    }
    
    /* Card display styling */
    .card-display {
        font-size: 2rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem;
        background-color: #f0f2f6;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    
    /* Results table styling */
    .results-table {
        font-size: 1rem;
    }
    
    /* Progress indicator */
    .progress-text {
        font-size: 1.3rem;
        text-align: center;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'game_state' not in st.session_state:
        st.session_state.game_state = GameState()
    if 'show_result' not in st.session_state:
        st.session_state.show_result = False
    if 'last_guess' not in st.session_state:
        st.session_state.last_guess = None
    if 'last_actual' not in st.session_state:
        st.session_state.last_actual = None
    if 'last_error' not in st.session_state:
        st.session_state.last_error = None


def format_card_display(hand: str) -> str:
    """Format hand string for better display."""
    if not hand:
        return ""
    cards = hand.split()
    # Add suit symbols for better visualization
    suit_symbols = {'s': '♠', 'h': '♥', 'd': '♦', 'c': '♣'}
    formatted = []
    for card in cards:
        rank = card[0]
        suit = card[1]
        formatted.append(f"{rank}{suit_symbols.get(suit, suit)}")
    return "  ".join(formatted)


def main():
    """Main application function."""
    initialize_session_state()
    
    game_state = st.session_state.game_state
    
    # Sidebar for settings
    with st.sidebar:
        st.header("⚙️ Settings")
        num_players = st.slider(
            "Number of Players",
            min_value=2,
            max_value=10,
            value=game_state.num_players if game_state.game_started else 2,
            disabled=game_state.game_started and not game_state.game_complete
        )
        
        st.markdown("---")
        st.markdown("### 📊 Game History")
        history = get_game_history(limit=5)
        if history:
            for game in history:
                st.text(f"Players: {game[2]} | Error: {game[3]:.2f}% | {game[1][:10]}")
        else:
            st.text("No games played yet")
    
    # Main content area
    st.title("♠️ Poker Equity Practice")
    st.markdown("Practice calculating pre-flop equity in No Limit Texas Hold'em")
    
    # Game not started
    if not game_state.game_started:
        st.markdown("### Ready to start?")
        st.markdown(f"Configure the number of players ({num_players}) in the sidebar, then click below to begin!")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🎮 Start Game", use_container_width=True):
                game_state.start_new_game(num_players)
                st.session_state.show_result = False
                st.rerun()
    
    # Game in progress
    elif game_state.game_started and not game_state.game_complete:
        round_info = game_state.get_current_round_info()
        
        # Progress indicator
        st.markdown(f'<div class="progress-text">Round {round_info["round"]} of 10</div>', 
                   unsafe_allow_html=True)
        
        # Show result from previous round if available
        if st.session_state.show_result and st.session_state.last_guess is not None:
            st.markdown("---")
            st.markdown("### 📊 Previous Round Result")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Your Guess", f"{st.session_state.last_guess:.2f}%")
            with col2:
                st.metric("Actual Equity", f"{st.session_state.last_actual:.2f}%")
            with col3:
                st.metric("Error", f"{st.session_state.last_error:.2f}%")
            
            st.markdown("---")
        
        # Current round
        st.markdown("### 🎴 Your Hand")
        hand_display = format_card_display(round_info["hand"])
        st.markdown(f'<div class="card-display">{hand_display}</div>', 
                   unsafe_allow_html=True)
        st.markdown(f"**Hand:** {round_info['hand']}")
        st.markdown(f"**Number of Players:** {game_state.num_players}")
        
        st.markdown("### 💭 Your Guess")
        st.markdown("What is your equity percentage? (0-100)")
        
        # Input for equity guess
        guess = st.number_input(
            "Equity (%)",
            min_value=0.0,
            max_value=100.0,
            value=50.0,
            step=0.1,
            format="%.2f",
            key=f"guess_input_{round_info['round']}"
        )
        
        # Submit button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("✅ Submit Guess", use_container_width=True):
                # Store result for display BEFORE submit_guess (which generates next round)
                current_equity = round_info["equity"]
                is_complete = game_state.submit_guess(guess)
                
                # Store result for display
                st.session_state.last_guess = guess
                st.session_state.last_actual = current_equity
                st.session_state.last_error = abs(guess - current_equity)
                st.session_state.show_result = True
                
                if is_complete:
                    st.rerun()
                else:
                    st.rerun()
    
    # Game complete
    elif game_state.game_complete:
        st.markdown("### 🎉 Game Complete!")
        
        summary = game_state.get_results_summary()
        
        # Overall statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Average Error", f"{summary['average_error']:.2f}%")
        with col2:
            st.metric("Players", summary['num_players'])
        with col3:
            st.metric("Rounds", summary['total_rounds'])
        
        st.markdown("---")
        
        # Detailed results table
        st.markdown("### 📋 Round-by-Round Results")
        
        results_data = []
        for round_data in summary['rounds']:
            results_data.append({
                'Round': round_data['round'],
                'Hand': round_data['hand'],
                'Your Guess (%)': f"{round_data['guess']:.2f}",
                'Actual Equity (%)': f"{round_data['actual']:.2f}",
                'Error (%)': f"{round_data['error']:.2f}"
            })
        
        df = pd.DataFrame(results_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Save to database
        if st.button("💾 Save Results to Database", use_container_width=True):
            try:
                game_id = save_game(
                    summary['num_players'],
                    summary['average_error'],
                    summary['total_rounds']
                )
                st.success(f"✅ Results saved! Game ID: {game_id}")
            except Exception as e:
                st.error(f"❌ Error saving results: {str(e)}")
        
        st.markdown("---")
        
        # New game button
        if st.button("🔄 Start New Game", use_container_width=True):
            game_state.reset()
            st.session_state.show_result = False
            st.session_state.last_guess = None
            st.session_state.last_actual = None
            st.session_state.last_error = None
            st.rerun()


if __name__ == "__main__":
    main()

