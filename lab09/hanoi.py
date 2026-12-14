
import sys

def move(n, source, destination, auxiliary, moves_made=0):
    """Print the numbered moves that take n disks from source to
    destination, and return the number of moves made so far."""
    if n == 0:
        return moves_made
    moves_made = move(n - 1, source, auxiliary, destination, moves_made)
    moves_made += 1
    print(f"Move {moves_made}: disk {n} from {source} to {destination}")
    return move(n - 1, auxiliary, destination, source, moves_made)

total_moves = move(3, "A", "B", "C")
print(f"Total moves: {total_moves}")



try:
    if len(sys.argv) != 2:
        raise ValueError("Exactly one argument is required")
    if not sys.argv[1].isdigit():
        raise ValueError("The argument must be a positive integer")
    number_of_disks = int(sys.argv[1])
    if number_of_disks <= 1 or number_of_disks > 20:
        raise ValueError(
            "The argument must be between 1 and 20, inclusive")
    total_moves = move(number_of_disks, "A", "B", "C")
    print(f"Total moves: {total_moves}")
except ValueError as e:
    print(f"Error: {e}")

