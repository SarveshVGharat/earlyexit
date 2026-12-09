"""Original integer-answer demonstration questions with checked references."""

PROBLEMS = [
    {
        "id": "boxes",
        "title": "Boxes and samples",
        "question": "A lab receives 7 boxes containing 24 samples each. It uses 39 samples. How many samples remain?",
        "answer": 129,
        "explanation": "7 × 24 − 39 = 129.",
    },
    {
        "id": "ratio",
        "title": "A ratio puzzle",
        "question": "A bag contains only red and blue counters. The ratio of red to blue counters is 3:5, and there are 64 counters in total. How many are red?",
        "answer": 24,
        "explanation": "There are 8 ratio units, each worth 8 counters. Red has 3 × 8 = 24.",
    },
    {
        "id": "price-gap",
        "title": "Two item prices",
        "question": "A notebook and a pen together cost 110 cents. The notebook costs 100 cents more than the pen. How many cents does the pen cost?",
        "answer": 5,
        "explanation": "If the pen costs x, then x + (x + 100) = 110, so x = 5.",
    },
    {
        "id": "percentages",
        "title": "Successive percentages",
        "question": "A quantity starts at 120, increases by 25%, and then decreases by 20% of its new value. What is the final quantity?",
        "answer": 120,
        "explanation": "120 × 1.25 × 0.8 = 120.",
    },
    {
        "id": "multiples",
        "title": "Overlapping multiples",
        "question": "What is the sum of all positive integers less than 40 that are divisible by 3 or by 5? Count integers divisible by both only once.",
        "answer": 368,
        "explanation": "Multiples of 3 sum to 273; multiples of 5 sum to 140. Subtract 15 + 30 = 45 counted twice: 368.",
    },
    {
        "id": "committee",
        "title": "A committee constraint",
        "question": "A group has 8 distinct researchers. How many committees of exactly 3 can be formed if two particular researchers must not both be on the committee? Committee order does not matter.",
        "answer": 50,
        "explanation": "There are C(8,3) = 56 committees. Exactly 6 contain both particular researchers, leaving 50.",
    },
    {
        "id": "algebra",
        "title": "Recover a product",
        "question": "Two numbers x and y satisfy x + y = 17 and x − y = 5. What is x times y?",
        "answer": 66,
        "explanation": "Adding the equations gives x = 11, then y = 6, and xy = 66.",
    },
    {
        "id": "dice",
        "title": "Count dice outcomes",
        "question": "A red die and a blue die each have faces numbered 1 through 6. How many ordered outcomes (red result, blue result) have a total of 9?",
        "answer": 4,
        "explanation": "The outcomes are (3,6), (4,5), (5,4), and (6,3).",
    },
    {
        "id": "digits",
        "title": "Arrange the digits",
        "question": "How many five-digit positive integers can be formed using the digits 1, 2, 3, 4, and 5 exactly once each, if the integer must be divisible by 5?",
        "answer": 24,
        "explanation": "The final digit must be 5; the other four can be arranged in 4! = 24 ways.",
    },
    {
        "id": "grid-paths",
        "title": "Paths around a point",
        "question": "On an integer grid, a path starts at (0,0) and ends at (4,3). Each step goes either one unit right or one unit up. How many such paths never visit (2,1)?",
        "answer": 17,
        "explanation": "There are C(7,3) = 35 paths. Paths through (2,1) number C(3,1) × C(4,2) = 18. The answer is 17.",
    },
]
