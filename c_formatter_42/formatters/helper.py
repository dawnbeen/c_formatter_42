# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    helper.py                                          :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: leo <leo@student.42.fr>                    +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2020/10/04 11:38:00 by cacharle          #+#    #+#              #
#    Updated: 2023/09/22 15:21:49 by leo              ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

from __future__ import annotations

import re
import typing

if typing.TYPE_CHECKING:
    from typing import Callable

# regex for a type
REGEX_TYPE = r"(?!return|goto)([a-z]+\s+)*[a-zA-Z_]\w*"
# regex for a c variable/function name
REGEX_NAME = r"\**[a-zA-Z_*()]\w*"
# regex for a name in a declaration context (with array and function ptr)
REGEX_DECL_NAME = r"\(?{name}(\[.*\])*(\s\=\s.*)?(\)\(.*\))?".format(name=REGEX_NAME)


def locally_scoped(func: Callable[[str], str]) -> Callable[[str], str]:
    """Apply the formatter on every local scopes of the content"""

    def wrapper(content: str) -> str:
        result = []
        search_start = 0
        function_start = re.compile(r"\)\n\{")
        while True:
            match = function_start.search(content, search_start)
            if match is None:
                result.append(content[search_start:])
                break

            closing_brace = _matching_brace(content, match.end() - 1)
            if closing_brace is None or closing_brace + 1 >= len(content):
                result.append(content[search_start:])
                break

            if content[closing_brace + 1] != "\n":
                result.append(content[search_start:])
                break

            body = content[match.end() : closing_brace].strip("\n")
            formatted_body = func(body)
            result.append(content[search_start : match.start()])
            if formatted_body.strip() == "":
                result.append(")\n{\n}\n")
            else:
                result.append(")\n{\n" + formatted_body + "\n}\n")
            search_start = closing_brace + 2

        return "".join(result)

    return wrapper


def _matching_brace(content: str, opening_brace: int) -> typing.Optional[int]:
    depth = 0
    string_delimiter = None
    escaped = False
    index = opening_brace
    while index < len(content):
        character = content[index]
        next_character = content[index + 1] if index + 1 < len(content) else ""
        if string_delimiter is not None:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == string_delimiter:
                string_delimiter = None
        elif character in "\"'":
            string_delimiter = character
        elif character == "/" and next_character == "/":
            newline = content.find("\n", index + 2)
            index = len(content) if newline == -1 else newline
            continue
        elif character == "/" and next_character == "*":
            end_comment = content.find("*/", index + 2)
            index = len(content) if end_comment == -1 else end_comment + 1
        elif character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None
