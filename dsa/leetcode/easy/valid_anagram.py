class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False

        seen_s: dict[str, int] = {}
        seen_t: dict[str, int] = {}

        for letter in s:
            seen_s[letter] = seen_s.get(letter, 0) + 1
        for letter in t:
            seen_t[letter] = seen_t.get(letter, 0) + 1

        return seen_s == seen_t


if __name__ == "__main__":
    sol = Solution()
    assert sol.isAnagram("anagram", "nagaram") is True
    assert sol.isAnagram("rat", "car") is False
    assert sol.isAnagram("a", "ab") is False
    assert sol.isAnagram("", "") is True
    print("OK")
