"""
climbing stairs
https://leetcode.com/problems/climbing-stairs/description/
"""

class Solution:
    '''fibo:
    this is a variant of fibonacci sequence, where f(n) = f(n-1) + f(n-2)
    '''
    def climbStairs(self, n: int) -> int:
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return b if n >= 1 else 1

