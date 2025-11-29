# Programming Assignment 5: Wumpus World Logic Agent

## Overview

In this assignment, you will implement a knowledge-based agent for the classic **Wumpus World** problem using First-Order Logic (FOL) inference. Your agent must navigate a dangerous grid world, using logical reasoning to determine which cells are safe to explore.

## The Wumpus World

The Wumpus World is a 4x4 grid containing:
- **Agent (A)**: You start at position (0,0)
- **Gold (G)**: Located at position (3,3) - your goal!
- **Pits (P)**: Falling into a pit ends the game
- **Wumpus (W)**: A monster that will eat you if you enter its cell

### Percepts

As you move through the world, you receive percepts about adjacent cells:
- **Breeze**: You feel a breeze if a pit is in an adjacent cell (up/down/left/right)
- **Stench**: You smell a stench if the Wumpus is in an adjacent cell
- **No percept**: All adjacent cells are safe!

### Rules

- You start at (0,0), which is always safe
- You can move up, down, left, or right (one cell at a time)
- The goal is at (3,3), which is always safe
- Your agent must use logic to determine safe moves

## What You Need to Implement

You must implement **three components** in `wumpus/ai.py`:

### 1. `KB.tell(self, cell, percepts)`

Update the knowledge base with percepts from a cell.

**Input:**
- `cell`: Tuple `(row, col)` of current position
- `percepts`: Dictionary `{"breeze": bool, "stench": bool}`

**Your Implementation Must:**
- Mark the current cell as visited and safe
- Apply FOL inference rules:
  - **No breeze** → all neighbors are NOT pits
  - **No stench** → all neighbors are NOT wumpus
  - **Breeze with 1 unknown neighbor** → that neighbor IS a pit
  - **Stench with 1 unknown neighbor** → that neighbor IS the wumpus
  - **Cell is both not_pit AND not_wumpus** → cell is SAFE
- Propagate inferences until no new knowledge can be derived

**Required KB Attributes to Maintain:**
```python
self.visited      # Set of visited cells
self.safe         # Set of cells known to be safe
self.not_pit      # Set of cells known NOT to have pits
self.pits         # Set of cells known to have pits
self.not_wumpus   # Set of cells known NOT to have wumpus
self.wumpus       # Wumpus location (tuple or None)
self.breezes      # Set of cells with breezes
self.stenches     # Set of cells with stenches
```

### 2. `KB.is_safe(self, cell)`

Return `True` if the KB entails that a cell is safe.

**Input:**
- `cell`: Tuple `(row, col)`

**Returns:**
- `True` if cell is safe (proven by KB)
- `False` if cell is dangerous or unknown

**Logic:**
- If cell is a known pit → `False`
- If cell is the wumpus → `False`
- If cell is in `self.safe` → `True`
- If cell is in both `self.not_pit` AND `self.not_wumpus` → `True`
- Otherwise → `False` (unknown is unsafe!)

### 3. `choose_safe_move(kb, agent_cell)`

Return the next safe move for the agent.

**Input:**
- `kb`: Knowledge base instance
- `agent_cell`: Current position `(row, col)`

**Returns:**
- `(row, col)` - Next safe cell to move to
- `None` - No safe moves available

**Strategy:**
- Try adjacent safe unvisited cells first
- If none available, return `None`

**Note:** Your simple implementation won't include backtracking. The autograder tests won't require it, but when using the GUI for testing, you may need to manually backtrack if the AI gets stuck.

## Important Notes

### Inference Requirements

Your KB must perform **iterative inference** until stable. Example:

```python
# Initial state
kb.tell((0, 0), {"breeze": False, "stench": False})
# Now (0,1) and (1,0) are marked as not_pit and not_wumpus

kb.tell((1, 0), {"breeze": True, "stench": False})
# Only (2,0) is unknown neighbor → must be a pit!
# Your code must detect this singleton inference
```

### Testing Philosophy

The autograder tests:
1. **Correctness**: FOL rules implemented correctly
2. **Completeness**: All entailed knowledge is derived
3. **Data Structures**: Required KB attributes are maintained
4. **Edge Cases**: Singleton inferences, multiple percepts, etc.

**The autograder does NOT test:**
- Backtracking or pathfinding
- Optimal move selection
- Board generation

## Running the GUI

To test your implementation visually:

```bash
python main.py
```

### GUI Controls:
- **Arrow Keys** or **On-screen buttons**: Move manually
- **AI Step**: Let the AI choose one move
- **AI Explore**: Let the AI explore automatically
- **New World**: Generate a new random board
- **Show Traps**: Toggle visibility of pits/wumpus (for debugging)

### Manual Backtracking

Since your `choose_safe_move` doesn't implement backtracking, the AI may get stuck in situations where:
- All adjacent cells are visited
- No unvisited safe cells are adjacent

**When this happens:**
- Use manual controls (arrow keys) to backtrack
- Move to a different area of the board
- Then let the AI continue with "AI Step" or "AI Explore"

This is **expected behavior** and won't affect your grade!

## Testing Your Code

### Unit Tests (Do This First!)

Create simple test cases to verify your logic:

```python
from wumpus.ai import KB, choose_safe_move

# Test 1: No breeze inference
kb = KB(4)
kb.tell((0, 0), {"breeze": False, "stench": False})
assert (0, 1) in kb.not_pit  # Should pass
assert kb.is_safe((0, 1))     # Should pass

# Test 2: Singleton pit inference
kb = KB(4)
kb.tell((0, 0), {"breeze": False, "stench": False})
kb.tell((1, 0), {"breeze": True, "stench": False})
assert (2, 0) in kb.pits      # Should pass

# Test 3: Choose safe move
kb = KB(4)
kb.tell((0, 0), {"breeze": False, "stench": False})
move = choose_safe_move(kb, (0, 0))
assert move in [(0, 1), (1, 0)]  # Should pass
```

### Running the Autograder Locally

```bash
cd ..  # Go to Pa5_autograder directory
python autograder/run_autograder.py --package starter
```

This will run all 25 test cases and show your score.

## Grading Breakdown (100 points)

### Unit Tests: KB.tell() Logic (30 points)
- No breeze/stench inference
- Visited cell tracking
- Singleton pit inference
- Singleton wumpus inference
- Knowledge accumulation
- Complex multi-step inference

### Unit Tests: KB.is_safe() (10 points)
- Known pits are unsafe
- Wumpus location is unsafe
- Inferred safe cells are safe

### Unit Tests: choose_safe_move() (20 points)
- Returns adjacent safe unvisited cell
- Prefers unvisited over visited
- Returns None when stuck
- Returns proper tuple format

### Scripted Scenarios (20 points)
- Corner position inference
- Wumpus triangulation
- Pit pattern recognition
- Safe corridor navigation
- All-safe board handling

### Integration Tests (20 points)
- Complete board exploration
- Pit avoidance
- Progressive knowledge growth
- Knowledge persistence
- Full game scenarios

## Common Pitfalls

1. **Forgetting to mark current cell as visited/safe**
   ```python
   def tell(self, cell, percepts):
       self.visited.add(cell)  # Don't forget this!
       self.safe.add(cell)     # And this!
   ```

2. **Not propagating inferences iteratively**
   ```python
   # Bad: Only one pass
   if not has_breeze:
       for nbr in adjacent(self.n, row, col):
           self.not_pit.add(nbr)

   # Good: Keep inferring until stable
   changed = True
   while changed:
       changed = False
       # ... apply all inference rules
       # Set changed = True when new knowledge found
   ```

3. **Forgetting singleton inference**
   ```python
   # Must check: if breezy cell has only 1 unknown neighbor
   candidates = self._unknown_neighbors_for_pit(breezy_cell)
   if len(candidates) == 1:
       self.pits.add(next(iter(candidates)))
   ```

4. **Wrong data structures**
   - Use `set()` for visited, safe, pits, etc.
   - Use `None` for wumpus until found, then a tuple

5. **Not updating breezes/stenches sets**
   ```python
   if has_breeze:
       self.breezes.add(cell)
   else:
       self.breezes.discard(cell)  # Remove if present
   ```

## Submission

Submit **only** your `ai.py` file to Gradescope.

**Do not submit:**
- `app.py` (GUI - provided)
- `main.py` (entry point - provided)
- `requirements.txt`
- Any other files

## Getting Help

1. **Test locally first**: Use simple test cases
2. **Use the GUI**: Visualize what your KB knows
3. **Add print statements**: Debug your inference logic
4. **Check the reference**: See `solutions/wumpus/ai.py` if stuck

## Tips for Success

1. **Start with `tell()`**: Get inference working before `choose_safe_move`
2. **Test incrementally**: Test each inference rule separately
3. **Use the adjacent() helper**: Don't rewrite neighbor logic
4. **Print your KB state**: See what your KB knows at each step
5. **Draw it out**: Sketch the board and mark what you know

## Example Walkthrough

```python
kb = KB(4)

# Step 1: Start at (0,0)
kb.tell((0, 0), {"breeze": False, "stench": False})
# KB now knows:
# - (0,0) is visited and safe
# - (0,1) and (1,0) are not_pit and not_wumpus → SAFE

# Step 2: Move to (0,1)
move = choose_safe_move(kb, (0, 0))  # Returns (0,1) or (1,0)
kb.tell((0, 1), {"breeze": True, "stench": False})
# KB now knows:
# - (0,1) is visited and safe
# - One of (0,2), (1,1) has a pit (but can't determine which)

# Step 3: Move to (1,0)
kb.tell((1, 0), {"breeze": True, "stench": False})
# KB now knows:
# - (1,1) must be a pit! (only common neighbor with breezes)
# - (1,1) is added to kb.pits
# - (0,2) and (2,0) are safe (no longer unknown)
```

Good luck, and may your inferences be sound and complete!
