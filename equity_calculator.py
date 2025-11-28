"""
Equity calculation for poker hands using pypokerengine.
"""
import random
from typing import List
from pypokerengine.engine.card import Card
from pypokerengine.engine.hand_evaluator import HandEvaluator


def card_string_to_card(card_str: str) -> Card:
    """
    Convert a card string (e.g., "As", "Kh", "2c") to a Card object.
    
    Args:
        card_str: Two-character string representing a card (rank + suit)
                  Format: rank (A, K, Q, J, T, 9-2) + suit (s, h, d, c)
    
    Returns:
        Card object
    """
    # pypokerengine uses: rank 1-13 (Ace=1, 2=2, ..., K=13)
    # and suit_index 0-3 (Club=0, Diamond=1, Heart=2, Spade=3)
    # Card ID = rank + 13 * suit_index (gives IDs 1-52)
    rank_map = {
        'A': 1, 'K': 13, 'Q': 12, 'J': 11, 'T': 10,
        '9': 9, '8': 8, '7': 7, '6': 6, '5': 5, '4': 4, '3': 3, '2': 2
    }
    # pypokerengine suit_index: s (Spade)=3, h (Heart)=2, d (Diamond)=1, c (Club)=0
    suit_index_map = {'s': 3, 'h': 2, 'd': 1, 'c': 0}
    
    if len(card_str) != 2:
        raise ValueError(f"Invalid card string: {card_str}")
    
    rank_char = card_str[0].upper()
    suit_char = card_str[1].lower()
    
    if rank_char not in rank_map or suit_char not in suit_index_map:
        raise ValueError(f"Invalid card string: {card_str}")
    
    rank = rank_map[rank_char]  # 1-13 (Ace=1)
    suit_index = suit_index_map[suit_char]  # 0-3
    
    # pypokerengine Card ID formula: rank + 13 * suit_index (IDs 1-52)
    card_id = rank + 13 * suit_index
    return Card.from_id(card_id)


def generate_random_hand(exclude_cards: List[Card]) -> List[Card]:
    """
    Generate a random 2-card hand excluding the specified cards.
    
    Args:
        exclude_cards: List of cards that cannot be in the hand
    
    Returns:
        List of 2 Card objects
    """
    # Generate all 52 cards (pypokerengine uses IDs 1-52)
    all_cards = [Card.from_id(i) for i in range(1, 53)]
    
    # Filter out excluded cards
    exclude_ids = {card.to_id() for card in exclude_cards}
    available_cards = [card for card in all_cards if card.to_id() not in exclude_ids]
    
    if len(available_cards) < 2:
        raise ValueError("Not enough cards available to generate hand")
    
    return random.sample(available_cards, 2)


def simulate_hand_result(user_hand: List[Card], opponent_hands: List[List[Card]], 
                         community_cards: List[Card] = None) -> int:
    """
    Simulate a single hand and return the winner index.
    
    Args:
        user_hand: User's 2-card hand
        opponent_hands: List of opponent 2-card hands
        community_cards: Community cards (5 cards for full board, None for pre-flop)
    
    Returns:
        Index of winner (0 for user, 1+ for opponents, -1 for tie)
    """
    if community_cards is None:
        # Pre-flop: need to deal 5 community cards
        all_used_cards = user_hand.copy()
        for opp_hand in opponent_hands:
            all_used_cards.extend(opp_hand)
        
        # Generate all 52 cards and filter (pypokerengine uses IDs 1-52)
        all_cards = [Card.from_id(i) for i in range(1, 53)]
        used_ids = {card.to_id() for card in all_used_cards}
        available_cards = [card for card in all_cards if card.to_id() not in used_ids]
        community_cards = random.sample(available_cards, 5)
    
    evaluator = HandEvaluator()
    
    # Evaluate all hands
    user_strength = evaluator.eval_hand(user_hand, community_cards)
    opponent_strengths = [
        evaluator.eval_hand(hand, community_cards) for hand in opponent_hands
    ]
    
    # Find winner (higher number is better in pypokerengine)
    all_strengths = [user_strength] + opponent_strengths
    best_strength = max(all_strengths)
    
    # Check for ties
    winners = [i for i, strength in enumerate(all_strengths) if strength == best_strength]
    
    if len(winners) > 1:
        return -1  # Tie
    return winners[0]  # 0 for user, 1+ for opponent


def calculate_equity(hand: str, num_players: int, num_simulations: int = 10000) -> float:
    """
    Calculate pre-flop equity for a given hand against random opponents.
    
    Args:
        hand: Two-card hand as string (e.g., "As Kh")
        num_players: Total number of players (including user)
        num_simulations: Number of Monte Carlo simulations to run
    
    Returns:
        Equity as a percentage (0-100)
    """
    if num_players < 2 or num_players > 10:
        raise ValueError("Number of players must be between 2 and 10")
    
    # Parse user's hand
    card_strings = hand.strip().split()
    if len(card_strings) != 2:
        raise ValueError(f"Hand must contain exactly 2 cards: {hand}")
    
    user_hand = [card_string_to_card(card_str) for card_str in card_strings]
    
    # Check for duplicate cards
    if user_hand[0] == user_hand[1]:
        raise ValueError("Hand cannot contain duplicate cards")
    
    wins = 0
    ties = 0
    
    for _ in range(num_simulations):
        # Generate opponent hands
        exclude_cards = user_hand.copy()
        opponent_hands = []
        
        for _ in range(num_players - 1):
            opp_hand = generate_random_hand(exclude_cards)
            opponent_hands.append(opp_hand)
            exclude_cards.extend(opp_hand)
        
        # Simulate the hand
        result = simulate_hand_result(user_hand, opponent_hands)
        
        if result == 0:
            wins += 1
        elif result == -1:
            ties += 1
    
    # Calculate equity: (wins + ties/2) / total_simulations * 100
    equity = (wins + ties / 2) / num_simulations * 100
    return equity


def generate_random_hand_string() -> str:
    """
    Generate a random 2-card hand as a string.
    
    Returns:
        String representation of hand (e.g., "As Kh")
    """
    ranks = ['A', 'K', 'Q', 'J', 'T', '9', '8', '7', '6', '5', '4', '3', '2']
    suits = ['s', 'h', 'd', 'c']
    
    # Generate two different cards
    card1 = random.choice(ranks) + random.choice(suits)
    card2 = random.choice(ranks) + random.choice(suits)
    
    # Ensure cards are different
    while card1 == card2:
        card2 = random.choice(ranks) + random.choice(suits)
    
    return f"{card1} {card2}"

