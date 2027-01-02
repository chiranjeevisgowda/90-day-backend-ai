class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        if not prices:
            return 0

        buy_price = prices[0]
        profit = 0

        for p in prices:
            if p < buy_price:
                buy_price = p
            else:
                profit = max(profit, p - buy_price)

        return profit


if __name__ == "__main__":
    sol = Solution()
    assert sol.maxProfit([7, 1, 5, 3, 6, 4]) == 5
    assert sol.maxProfit([7, 6, 4, 3, 1]) == 0
    assert sol.maxProfit([]) == 0
    print("OK")
