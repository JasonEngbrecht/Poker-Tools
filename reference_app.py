"""
Preflop Equity Reference App - Generates comprehensive equity table for all starting hands.
This is a CLI application that runs locally and outputs results to CSV.
"""
import csv
from datetime import datetime
from typing import List, Tuple, Dict
from equity_calculator import calculate_equity
from config import NUM_PLAYERS, NUM_SIMULATIONS


def generate_all_starting_hands() -> List[Tuple[str, str]]:
    """
    Generate all 169 unique starting hand combinations.
    
    Returns:
        List of tuples: (hand_notation, hand_string)
        Example: [("AA", "As Ah"), ("AKs", "As Ks"), ("AKo", "As Kh"), ...]
    """
    ranks = ['A', 'K', 'Q', 'J', 'T', '9', '8', '7', '6', '5', '4', '3', '2']
    hands = []
    
    # 1. Generate 13 pocket pairs (AA, KK, QQ, ..., 22)
    for rank in ranks:
        notation = rank + rank
        # Use two different suits for pocket pairs
        hand_string = f"{rank}s {rank}h"
        hands.append((notation, hand_string))
    
    # 2. Generate 78 suited hands (AKs, AQs, ..., 23s)
    for i, rank1 in enumerate(ranks):
        for rank2 in ranks[i+1:]:
            notation = rank1 + rank2 + 's'
            # Both cards same suit (use spades as default)
            hand_string = f"{rank1}s {rank2}s"
            hands.append((notation, hand_string))
    
    # 3. Generate 78 offsuit hands (AKo, AQo, ..., 23o)
    for i, rank1 in enumerate(ranks):
        for rank2 in ranks[i+1:]:
            notation = rank1 + rank2 + 'o'
            # Different suits
            hand_string = f"{rank1}s {rank2}h"
            hands.append((notation, hand_string))
    
    # Verify we generated exactly 169 hands (13 pairs + 78 suited + 78 offsuit)
    expected_count = 13 + 78 + 78
    if len(hands) != expected_count:
        raise ValueError(f"Expected {expected_count} hands, but generated {len(hands)}")
    
    return hands


def calculate_all_equities(num_players: int, num_simulations: int = NUM_SIMULATIONS) -> List[Dict]:
    """
    Calculate equity for all starting hands.
    
    Args:
        num_players: Total number of players (including user)
        num_simulations: Number of Monte Carlo simulations per hand
    
    Returns:
        List of dictionaries with hand notation, hand string, equity, and rank
    """
    hands = generate_all_starting_hands()
    results = []
    total_hands = len(hands)
    
    print(f"Calculating preflop equity for {total_hands} starting hands...")
    print(f"Number of players: {num_players}")
    print(f"Simulations per hand: {num_simulations}")
    print("-" * 60)
    
    for idx, (notation, hand_string) in enumerate(hands, 1):
        print(f"[{idx}/{total_hands}] Calculating {notation}...", end=" ", flush=True)
        
        try:
            equity = calculate_equity(hand_string, num_players, num_simulations)
            results.append({
                'notation': notation,
                'hand_string': hand_string,
                'equity': equity
            })
            print(f"✓ {equity:.2f}%")
        except Exception as e:
            print(f"✗ Error: {e}")
            # Store with error indicator
            results.append({
                'notation': notation,
                'hand_string': hand_string,
                'equity': -1.0  # Error indicator
            })
    
    # Sort by equity (highest first) and assign ranks
    results.sort(key=lambda x: x['equity'], reverse=True)
    for rank, result in enumerate(results, 1):
        result['rank'] = rank
    
    return results


def export_to_csv(data: List[Dict], filename: str, num_players: int):
    """
    Export equity data to CSV file.
    
    Args:
        data: List of dictionaries with hand data
        filename: Output CSV filename
        num_players: Number of players used in calculations
    """
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Rank', 'Hand', 'Equity (%)', 'Hand_String']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write header
        writer.writeheader()
        
        # Write data rows
        for item in data:
            writer.writerow({
                'Rank': item['rank'],
                'Hand': item['notation'],
                'Equity (%)': f"{item['equity']:.4f}" if item['equity'] >= 0 else "ERROR",
                'Hand_String': item['hand_string']
            })
    
    # Create a separate metadata file
    metadata_filename = filename.replace('.csv', '_metadata.txt')
    with open(metadata_filename, 'w', encoding='utf-8') as metafile:
        metafile.write("Preflop Equity Reference Table\n")
        metafile.write("=" * 40 + "\n")
        metafile.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        metafile.write(f"Number of Players: {num_players}\n")
        metafile.write(f"Total Hands: {len(data)}\n")
        valid_results = [r for r in data if r['equity'] >= 0]
        if valid_results:
            equities = [r['equity'] for r in valid_results]
            metafile.write(f"Highest Equity: {valid_results[0]['notation']} - {valid_results[0]['equity']:.2f}%\n")
            metafile.write(f"Lowest Equity: {valid_results[-1]['notation']} - {valid_results[-1]['equity']:.2f}%\n")
            metafile.write(f"Average Equity: {sum(equities) / len(equities):.2f}%\n")
    
    print(f"\n✓ Results exported to: {filename}")
    print(f"✓ Metadata exported to: {metadata_filename}")


def main():
    """Main entry point for the reference app."""
    print("=" * 60)
    print("Preflop Equity Reference App")
    print("=" * 60)
    print()
    
    # Validate configuration
    if NUM_PLAYERS < 2 or NUM_PLAYERS > 10:
        print(f"Error: NUM_PLAYERS must be between 2 and 10 (got {NUM_PLAYERS})")
        print("Please edit config.py to set a valid number of players.")
        return
    
    if NUM_SIMULATIONS < 1:
        print(f"Error: NUM_SIMULATIONS must be at least 1 (got {NUM_SIMULATIONS})")
        print("Please edit config.py to set a valid number of simulations.")
        return
    
    # Calculate equities
    results = calculate_all_equities(NUM_PLAYERS, NUM_SIMULATIONS)
    
    # Export to CSV
    filename = f"preflop_equity_{NUM_PLAYERS}players.csv"
    export_to_csv(results, filename, NUM_PLAYERS)
    
    # Print summary statistics
    print()
    print("=" * 60)
    print("Summary Statistics")
    print("=" * 60)
    valid_results = [r for r in results if r['equity'] >= 0]
    if valid_results:
        equities = [r['equity'] for r in valid_results]
        print(f"Highest Equity: {valid_results[0]['notation']} - {valid_results[0]['equity']:.2f}%")
        print(f"Lowest Equity: {valid_results[-1]['notation']} - {valid_results[-1]['equity']:.2f}%")
        print(f"Average Equity: {sum(equities) / len(equities):.2f}%")
    print()
    print("Done!")


if __name__ == "__main__":
    main()
