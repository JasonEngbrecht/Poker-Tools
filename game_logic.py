"""
Game state management and scoring for poker equity practice.
"""
from typing import List, Optional
from equity_calculator import calculate_equity, generate_random_hand_string


class GameState:
    """Manages the state of a poker equity practice game."""
    
    def __init__(self):
        self.current_round = 0
        self.num_players = 2
        self.user_guesses: List[float] = []
        self.actual_equities: List[float] = []
        self.errors: List[float] = []
        self.hands: List[str] = []  # Store all hands for each round
        self.current_hand: Optional[str] = None
        self.current_equity: Optional[float] = None
        self.game_started = False
        self.game_complete = False
    
    def start_new_game(self, num_players: int):
        """Initialize a new game with the specified number of players."""
        self.current_round = 0
        self.num_players = num_players
        self.user_guesses = []
        self.actual_equities = []
        self.errors = []
        self.hands = []
        self.current_hand = None
        self.current_equity = None
        self.game_started = True
        self.game_complete = False
        self._generate_new_round()
    
    def _generate_new_round(self):
        """Generate a new hand and calculate its equity."""
        self.current_hand = generate_random_hand_string()
        self.current_equity = calculate_equity(self.current_hand, self.num_players)
        self.current_round += 1
    
    def submit_guess(self, guess: float) -> bool:
        """
        Submit a user's equity guess for the current round.
        
        Args:
            guess: User's equity guess (0-100)
        
        Returns:
            True if game is complete after this guess, False otherwise
        """
        if not self.game_started or self.game_complete:
            return False
        
        if self.current_equity is None:
            return False
        
        # Store the guess, actual equity, and hand
        self.user_guesses.append(guess)
        self.actual_equities.append(self.current_equity)
        self.hands.append(self.current_hand)
        
        # Calculate error (absolute difference)
        error = abs(guess - self.current_equity)
        self.errors.append(error)
        
        # Check if game is complete
        if self.current_round >= 10:
            self.game_complete = True
            return True
        
        # Generate next round
        self._generate_new_round()
        return False
    
    def is_complete(self) -> bool:
        """Check if the game is complete (10 rounds finished)."""
        return self.game_complete
    
    def get_average_error(self) -> float:
        """Calculate the average absolute error across all completed rounds."""
        if not self.errors:
            return 0.0
        return sum(self.errors) / len(self.errors)
    
    def get_results_summary(self) -> dict:
        """
        Get a summary of the game results.
        
        Returns:
            Dictionary containing:
            - rounds: List of round data (guess, actual, error)
            - average_error: Average absolute error
            - num_players: Number of players in the game
        """
        rounds_data = []
        for i in range(len(self.user_guesses)):
            rounds_data.append({
                'round': i + 1,
                'hand': self.hands[i] if i < len(self.hands) else 'N/A',
                'guess': self.user_guesses[i],
                'actual': self.actual_equities[i],
                'error': self.errors[i]
            })
        
        return {
            'rounds': rounds_data,
            'average_error': self.get_average_error(),
            'num_players': self.num_players,
            'total_rounds': len(self.user_guesses)
        }
    
    def get_current_round_info(self) -> dict:
        """
        Get information about the current round.
        
        Returns:
            Dictionary with current round number, hand, and equity (if available)
        """
        return {
            'round': self.current_round,
            'hand': self.current_hand,
            'equity': self.current_equity
        }
    
    def reset(self):
        """Reset the game state."""
        self.__init__()

