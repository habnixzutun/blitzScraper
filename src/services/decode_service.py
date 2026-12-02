def decode(s: str) -> str:
    """
    Dekodiert LZW-komprimierte WebSocket-Nachrichten von Blitzortung.
    """
    dictionary = {}

    chars = list(s)

    c = chars[0]
    prev = c
    output = [c]

    next_code = 256

    for i in range(1, len(chars)):
        code = ord(chars[i])

        if code < 256:
            entry = chars[i]
        elif code in dictionary:
            entry = dictionary[code]
        else:
            entry = prev + c

        output.append(entry)

        c = entry[0]

        dictionary[next_code] = prev + c
        next_code += 1

        prev = entry

    return "".join(output)
