class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        seen = set()
        for item in nums:
            if item in seen:
                return True
            seen.add(item)
        return False


if __name__ == "__main__":
    sol = Solution()
    assert sol.containsDuplicate([1, 2, 3, 1]) is True
    assert sol.containsDuplicate([1, 2, 3, 4]) is False
    assert sol.containsDuplicate([1, 1, 1, 3, 3, 4, 3, 2, 4, 2]) is True
    print("OK")
