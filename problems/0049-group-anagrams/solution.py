"""
group anagrams
https://leetcode.com/problems/group-anagrams/description/
"""

class Solution:
    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
        groups = {}
        for c in strs:
            key = "".join(sorted(c))
            groups.setdefault(key, []).append(c)
        return sorted(sorted(g) for g in groups.values())


if __name__ == "__main__":
    sol = Solution()
    # quick manual check while iterating
    print(sol.groupAnagrams(["eat", "tea", "tan", "ate", "nat", "bat"]))