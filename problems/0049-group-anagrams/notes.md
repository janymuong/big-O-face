# notes — group anagrams

**approach:**

Words that are anagrams share the same sorted letters, so use the sorted letters as a dictionary key. Then sort within each group and sort the groups by their first word.

**time complexity:**

Time is O(n x k log k) for n words of length at most k, plus the final sorting

**space complexity:**

**gotchas / follow-ups:**

Watch for the empty list (returns []) and an empty string (returns [[""]]).
