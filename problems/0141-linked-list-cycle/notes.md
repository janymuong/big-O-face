# notes — linked list cycle

**approach:**
Floyd's tortoise and hare. If a cycle exists, the fast pointer eventually laps the slow one. If not, fast reaches the end.

**time complexity:** O(n) time  
**space complexity:** O(1) space. 

**gotchas / follow-ups:**
- the while condition guards against None.  
- use is, not ==, to compare nodes.