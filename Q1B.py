from math import gcd
from collections import defaultdict
def max_points_on_line(customer_locations):
    n = len(customer_locations)
    if n <= 2:
        return n
    max_count = 0
    for i in range(n):
        slopes = defaultdict(int)
        duplicate = 1
        for j in range(i + 1, n):
            dx = customer_locations[j][0] - customer_locations[i][0]
            dy = customer_locations[j][1] - customer_locations[i][1]
            if dx == 0 and dy == 0:
                duplicate += 1
                continue
            g = gcd(abs(dx), abs(dy))
            dx //= g
            dy //= g

            if dx < 0:
                dx, dy = -dx, -dy
            elif dx == 0:
                dy = abs(dy)
            slopes[(dx, dy)] += 1
        if slopes:
            max_count = max(max_count, max(slopes.values()) + duplicate)
        else:
            max_count = max(max_count, duplicate)
    return max_count
customer_locations = [[1,1],[3,2],[5,3],[4,1],[2,3],[1,4]]
print(f"Output: {max_points_on_line(customer_locations)}")  # Expected: 4