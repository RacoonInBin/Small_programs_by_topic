#!/usr/bin/python3
"""
Little bit adjusted script from The art of the randomness book
"""
import re
import sys

"""
    HOW TO USE:
            ENCODE
        >>> python3 steg_fixed_offset.py [encode] [offset: int] [message to encode] [text file to decipher] [output file]

            DECODE
        >>> python3 steg_fixed_offset.py [decode] [offset: int] [encoded text file] [output text file]

        >>> python3 ste_fixed_offset.py encode 2 message.txt alice.txt output.txt
        >>> python3 steg_fixed_offset.py decode 2 output.txt tmp.txt
"""
def main() -> None:
    offset = int(sys.argv[2])
    if (sys.argv[1] == "encode"):
        sfile = sys.argv[3]
        pfile = sys.argv[4]
        dfile = sys.argv[5]
        encode(offset, sfile, pfile, dfile)
    elif (sys.argv[1] == "decode"):
        dfile = sys.argv[3]
        sfile = sys.argv[4]
        decode(offset, dfile, sfile)
    else:
        print("Unknown option")    

def process_text(txt: str) -> list[str]:
    """remove any non-character letters, upperace characters and return list of words"""
    return re.findall(r"[^\W\d_]+", txt.upper()) 



def encode(offset: int, sfile: str, pfile: str, dfile: str) -> None:
    """Encode a message file"""
    msg = process_text(open(sfile).read())
    pool = process_text(open(pfile).read())
    
    enc = []
    idx = 0
    for word in msg:
        for c in word:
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

    with open(dfile, "w") as f:
        f.write(" ".join(enc)+"\n")


def decode(offset: int, dfile: str, sfile: str) -> None:
    """Decode a message file"""
    encoded = process_text(open(dfile).read())
    plain = ""
    for word in encoded:
        plain += word[offset]
    with open(sfile, "w") as f:
        f.write(plain + "\n")

if __name__ == "__main__":
    main()