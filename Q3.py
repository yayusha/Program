def max_profit(max_trades, daily_prices):
    n = len(daily_prices)
    if n == 0 or max_trades == 0:
        return 0

    # If max_trades >= n//2, we can make unlimited transactions
    if max_trades >= n // 2:
        profit = 0
        for i in range(1, n):
            if daily_prices[i] > daily_prices[i - 1]:
                profit += daily_prices[i] - daily_prices[i - 1]
        return profit

    # DP table: dp[k][i] = max profit using at most k transactions up to day i
    dp = [[0] * n for _ in range(max_trades + 1)]

    for k in range(1, max_trades + 1):
        max_so_far = -daily_prices[0]  # best profit if we bought on some day
        for i in range(1, n):
            dp[k][i] = max(dp[k][i - 1], daily_prices[i] + max_so_far)
            max_so_far = max(max_so_far, dp[k - 1][i] - daily_prices[i])

    return dp[max_trades][n - 1]


# Example 1
max_trades = 2
daily_prices = [2000, 4000, 1000]
print(f"Output: {max_profit(max_trades, daily_prices)}")  # Expected: 2000
