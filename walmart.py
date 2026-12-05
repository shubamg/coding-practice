"""
function convert input string -> integer
hundred -> 100
minus ten -> -10
Input:
 "42"

Output:
 42


Input:
 "   -42"

Output:
 -42

Input:
 "4193 with words"

Output:
 4193

 "-41 54"

 "


 "41.54"

 "41.54 45"

"""

"""
Solution:
- split into tokens 
- remove tokens with non-digits (Use regex)
- join the tokens to get a new string
- use float function to return an float
"""
digits = set([str(i) for i in range(10)])
digits.add('-')
digits.add('.')
def is_valid(token):
    for c in token:
        if c not in digits:
            return False
    return True

def to_int(s):
    tokens = s.split()
    valid_tokens = []
    for token in tokens:
        if is_valid(token):
            valid_tokens.append(token)
            if '.' in token:
                break
    valid_str = ''.join(valid_tokens)
    return int(float(valid_str))

assert to_int("41") == 41
assert to_int("-41") == -41
assert to_int("4.451") == 4
assert to_int("-4.451") == -4
assert to_int( "-41 54") == -4154
