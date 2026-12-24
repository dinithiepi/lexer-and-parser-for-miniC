"""TH1, part 1: the lexer (SPEC.md, section 1).

Write this by hand. You may ask the Stage 1 tutor to explain ideas,
but not to write the code. The AI-written version goes in a separate folder.
"""
from dataclasses import dataclass

from .errors import MiniCError

KEYWORDS = {
    "int": "INT", "bool": "BOOL", "void": "VOID",
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}


@dataclass
class Token:
    kind: str      # e.g. "ID", "LE", "EOF"
    text: str      # the lexeme, e.g. "count", "<=", "" for EOF
    line: int      # line on which the token starts (from 1)


def tokenize(src: str) -> list[Token]:
    """Return the tokens of src, ending with an EOF token.

    Raise MiniCError(line, message) on the first lexical error.
    Remember the two rules: maximal munch, then keyword priority.
    """
    tokens = []
    i, line = 0, 1
    # TODO: your lexer here
    while i < len(src):
        c = src[i]
      
      # new line and whitespace tabs remove
        if c == " " or c == "\t" or c == "\r": 
            i=i+1
        elif c =="\n":
            line=line+1
            i=i+1

       # check for numbers or start with underscor
        elif c.isdigit():                
            start = i                    
            while i < len(src) and src[i].isdigit():
                i += 1                   
            number = src[start:i]        
            tokens.append(Token("NUM", number, line))
        elif c.isalpha() or c == "_":   
            start = i
            while i < len(src) and (src[i].isalnum() or src[i] == "_"):
                i += 1                   
            word = src[start:i]

            if word in KEYWORDS:
                kind = KEYWORDS[word]            
            else:
                kind = "ID"          

            tokens.append(Token(kind, word, line)) 
        
        #identify symbols
        elif c == "+":
            tokens.append(Token("PLUS", "+", line))
            i += 1  
        elif c == "-":
            tokens.append(Token("MINUS", "-", line))
            i += 1
        elif c == "*":
            tokens.append(Token("STAR", "*", line))
            i += 1 
        elif c == "%":
            tokens.append(Token("PERCENT", "%", line))
            i += 1
        elif c == "(":
            tokens.append(Token("LPAREN", "(", line))
            i += 1
        elif c == ")":
            tokens.append(Token("RPAREN", ")", line))
            i += 1
        elif c == "{":
            tokens.append(Token("LBRACE", "{", line))
            i += 1
        elif c == "}":
            tokens.append(Token("RBRACE", "}", line))
            i += 1
        elif c == ";":
            tokens.append(Token("SEMI", ";", line))
            i += 1
        elif c == ",":
            tokens.append(Token("COMMA", ",", line))
            i += 1  


            # 2 character symbols
        elif c == "<":
            if i + 1 < len(src) and src[i + 1] == "=":   
                tokens.append(Token("LE", "<=", line))
                i += 2                                    
            else:
                tokens.append(Token("LT", "<", line))
                i += 1    
        elif c == ">":
            if i + 1 < len(src) and src[i + 1] == "=":    
                tokens.append(Token("GE", ">=", line))
                i += 2                                    
            else:
                tokens.append(Token("GT", ">", line))
                i += 1
        elif c == "=":
            if i + 1 < len(src) and src[i + 1] == "=":   
                tokens.append(Token("EQ", "==", line))
                i += 2                                    
            else:
                tokens.append(Token("ASSIGN", "=", line))
                i += 1
        elif c == "!":
            if i + 1 < len(src) and src[i + 1] == "=":   
                tokens.append(Token("NE", "!=", line))
                i += 2                                    
            else:
                tokens.append(Token("NOT", "!", line))
                i += 1
        elif c == "&":
            if i + 1 < len(src) and src[i + 1] == "&":   
                tokens.append(Token("AND", "&&", line))
                i += 2                                    
            else:
                raise MiniCError(line, "lone & is not allowed")
                i += 1
        elif c == "|":
            if i + 1 < len(src) and src[i + 1] == "|":   
                tokens.append(Token("OR", "||", line))
                i += 2                                    
            else:
                raise MiniCError(line, "lone | is not allowed")
                i += 1



        # "/" can start a line comment, a block comment, or be divide
        elif c == "/":
            nxt = src[i + 1] if i + 1 < len(src) else ""   

            if nxt == "/":                       
                while i < len(src) and src[i] != "\n":
                    i += 1                       

            elif nxt == "*":                     
                start_line = line                
                i += 2                           
                while True:
                    if i >= len(src):            
                        raise MiniCError(start_line, "unterminated comment")      
                    if src[i] == "*" and i + 1 < len(src) and src[i + 1] == "/":
                        i += 2                   
                        break                    
                    if src[i] == "\n":
                        line=line+1                  
                    i += 1

            else:                                
                tokens.append(Token("SLASH", "/", line))
                i += 1

        else :
            raise MiniCError(line, "unexpected character ")

    tokens.append(Token("EOF", "", line))
    return tokens
