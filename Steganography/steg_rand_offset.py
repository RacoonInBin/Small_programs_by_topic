#!/usr/bin/python3
"""
Little bit adjusted script from The art of the randomness book

generate random offset number and than encode text in file. Use generated key to decode the text
"""
import re
import sys
from randomness_engine import *

"""
    HOW TO USE:
            ENCODE
        >>> python3 steg_rand_offset.py [file message_to_encode] [file use for encode] [output text file]

            DECODE
        >>> python3 steg_rand_offset.py [key from encode run] [encoded file] [decoded file]

        >>> python3 steg_rand_offset.py message.txt alice.txt output.txt
        >>> python3 steg_fixed_offset.py 438374 encoded.txt decoded.txt
"""
def main() -> None:
    if (len(sys.argv) == 1):
        print()
        print("steg_text <message> <pool> <output> | <key> <output> <message>")
        print()
        print("  <message> - plaintext message")
        print("  <pool>    - embedding text")
        print("  <output>  - embedded text")
        print("  <key>     - key for restoring plaintext")
        print()
        exit(0)

    try:
        key = int(sys.argv[1])
    except:
        mfile = sys.argv[1]
        pfile = sys.argv[2]
        ofile = sys.argv[3]
        encode(mfile, pfile, ofile)
    else:    
        ofile = sys.argv[2]
        mfile = sys.argv[3]
        decode(key, ofile, mfile)  

def process_text(txt: str) -> list[str]:
    """remove any non-character letters, upperace characters and return list of words"""
    return re.findall(r"[^\W\d_]+", txt.upper()) 

def encode(mfile: str, pfile: str, ofile: str) -> None:
    """Encode a message file"""
    msg = process_text(open(mfile).read())
    pool = process_text(open(pfile).read())
    key = Reng(mode = 'int', low = 10_000, high = 1_000_000).random()
    rng = Reng(mode = 'int', low = 1, high = 5, seed = key)
    
    enc = []
    idx = 0
    for word in msg:
        for c in word:
            offset = rng.random()
            done = False
            while (not done) and (idx < len(pool)):
                # skip shorter words than offset
                if (len(pool[idx]) <= offset):
                    pass
                # skip words that not contain the same letter as "c" in offset
                elif (pool[idx][offset] != c):
                    pass
                else:
                    enc.append(pool[idx])
                    done = True
                idx += 1

    with open(ofile, "w") as f:
        f.write(" ".join(enc)+"\n")
    print(f"Your secret key is {key}")

def decode(key: int, ofile: str, mfile: str) -> None:
    """Decode a message file"""
    encoded = process_text(open(ofile).read())
    rng = Reng(mode = 'int', low = 1, high = 5, seed = key)
    plain = ""
    for word in encoded:
        plain += word[rng.random()]
    with open(mfile, "w") as f:
        f.write(plain + "\n")

if __name__ == "__main__":
    main()