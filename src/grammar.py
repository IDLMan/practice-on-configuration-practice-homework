"""Lark grammar for homework variant 21."""

GRAMMAR = r"""
start: declaration*
declaration: NAME "=" value
?value: OCTAL -> number
      | array
      | mapping
      | reference
array: "(" "list" value* ")"
mapping: "[" [entry ("," entry)* [","]] "]"
entry: NAME "=>" value
reference: "." "{" NAME "}" "."
NAME: /[_A-Z][_a-zA-Z0-9]*/
OCTAL: /0[oO][0-7]+/
%import common.WS
%ignore WS
%ignore /%\{[\s\S]*?%\}/
"""
