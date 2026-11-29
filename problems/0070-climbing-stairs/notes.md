# notes — climbing stairs

**approach:**
The ways to reach step n equal the ways to reach n-1 plus the ways to reach n-2, which is the Fibonacci sequence. Keep only the last two values.

**time complexity:**
**space complexity:**

 O(n) time, O(1) space. Plain recursion without a cache is O(2^n) and times out.

**gotchas / follow-ups:**
