"""Find longest palindromic substrings with quadratic and linear algorithms."""


def center_expansion(text: str) -> str:
    """Return the leftmost longest palindrome by expanding around all centers."""
    n = len(text)
    best_start, best_length = 0, 0

    for center in range(n):
        # Handle an odd palindrome and the even palindrome to its right.
        for left, right in ((center, center), (center, center + 1)):
            while left >= 0 and right < n and text[left] == text[right]:
                left -= 1
                right += 1
            # The last matching interval ends just inside the failed comparison.
            start, length = left + 1, right - left - 1
            if length > best_length or (length == best_length and start < best_start):
                best_start, best_length = start, length

    return text[best_start : best_start + best_length]


def manacher(text: str) -> str:
    """Return the leftmost longest palindrome using Manacher's linear scan."""
    n = len(text)
    if n == 0:
        return ""

    best_start, best_length = 0, 1
    odd = [0] * n
    left, right = 0, -1

    for i in range(n):
        # Mirror a known radius inside the rightmost odd palindrome.
        radius = 1 if i > right else min(odd[left + right - i], right - i + 1)
        while i - radius >= 0 and i + radius < n and text[i - radius] == text[i + radius]:
            radius += 1
        odd[i] = radius
        start, length = i - radius + 1, 2 * radius - 1
        if length > best_length or (length == best_length and start < best_start):
            best_start, best_length = start, length
        if i + radius - 1 > right:
            left, right = i - radius + 1, i + radius - 1

    even = [0] * n
    left, right = 0, -1

    for i in range(n):
        # The even radius counts matching pairs around the gap before i.
        radius = 0 if i > right else min(even[left + right - i + 1], right - i + 1)
        while i - radius - 1 >= 0 and i + radius < n and text[i - radius - 1] == text[i + radius]:
            radius += 1
        even[i] = radius
        start, length = i - radius, 2 * radius
        if length > best_length or (length == best_length and start < best_start):
            best_start, best_length = start, length
        if i + radius - 1 > right:
            left, right = i - radius, i + radius - 1

    return text[best_start : best_start + best_length]
