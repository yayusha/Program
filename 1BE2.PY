def word_break(user_query, marketing_keywords_dictionary):
    word_set = set(marketing_keywords_dictionary)
    results = []

    def backtrack(start, current_sentence):
        if start == len(user_query):
            results.append(" ".join(current_sentence))
            return
        
        for end in range(start + 1, len(user_query) + 1):
            word = user_query[start:end]
            if word in word_set:
                current_sentence.append(word)
                backtrack(end, current_sentence)
                current_sentence.pop()

    backtrack(0, [])
    return results


# Example 2 - Complex Keyword Combinations
user_query = "visitkathmandunepal"
marketing_keywords_dictionary = ["visit", "kathmandu", "nepal", "visitkathmandu", "kathmandunepal"]
print(f"Output: {word_break(user_query, marketing_keywords_dictionary)}")
# Expected: ["visit kathmandu nepal", "visitkathmandu nepal", "visit kathmandunepal"]