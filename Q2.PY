class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
def max_path_sum(root):
    max_sum = [float('-inf')]
    def dfs(node):
        if not node:
            return 0
        left_gain  = max(0, dfs(node.left))
        right_gain = max(0, dfs(node.right))
        current_path = node.val + left_gain + right_gain
        max_sum[0] = max(max_sum[0], current_path)
        return node.val + max(left_gain, right_gain)
    dfs(root)
    return max_sum[0]

# Example 1: root = [1, 2, 3]
root1 = TreeNode(1)
root1.left  = TreeNode(2)
root1.right = TreeNode(3)
print(f"Example 1 Output: {max_path_sum(root1)}")

# Example 2: root = [-10, 9, 20, null, null, 15, 7]
root2 = TreeNode(-10)
root2.left        = TreeNode(9)
root2.right       = TreeNode(20)
root2.right.left  = TreeNode(15)
root2.right.right = TreeNode(7)
print(f"Example 2 Output: {max_path_sum(root2)}")
