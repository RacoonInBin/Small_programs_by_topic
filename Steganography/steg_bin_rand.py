#!/usr/bin/python3
"""
Little bit adjusted script from The art of the randomness book

Hide binary file (png etc.) inside random binary file (random proved by ent program)
"""
import re
import sys
from randomness_engine import *
import numpy as np
import numpy.typing as npt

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
        print("steg_random <key> <source> <dest> [<pool>]")
        print()
        print("<key>    - pseudorandom generator key")
        print("<source> - source file to encode or decode")
        print("<dest>   - output file name")
        print("<pool>   - if present, random pool ==> encode")
        print("           otherwise, no pool ==> decode")
        print()
        exit(0)

    key = int(sys.argv[1])
    # source_file = file to encode (file etc.) / decode (binary file with insertion)
    source_file = sys.argv[2]
    dump_file = sys.argv[3]
    pool_file = sys.argv[4] if len(sys.argv) == 5 else ""

    if (pool_file == ""):
        #  decode
        decode(key, source_file, dump_file)
    else:
        #  encode
        encode(key, source_file, dump_file, pool_file)


def make_bit(byts):
    """Convert an array of bytes to bits
    
    Examples
    --------
        >>> print(MakeBit(np.array([1])))
        >>> [0 0 0 0 0 0 0 1] <class 'numpy.ndarray'>
        >>> print(MakeBit(np.array([255, 101])))
        >>> [1 1 1 1 1 1 1 1 0 1 1 0 0 1 0 1]

        TODO: možná omezit na 255?
    """
    b = np.zeros(8*len(byts), dtype="uint8")
    idx = 0
    for byte in byts:
        
        if (byte > 255):
            raise ValueError("Array integer must be less than 255 to convert it to binary array")

        binary_string = format(byte, "08b")
        for bit in binary_string:
            b[idx] = int(bit)
            idx += 1
    return b

def make_byte(b: nptNDArray[np.bool_]) -> npt.NDArray[np.bool_]:
    """Convert array of bits to bytes
    
    Examples
    --------
        >>> print(MakeByte(np.array([1,1,1,1,1,1,1,1])))
        >>> [255]
        >>> print(MakeByte(np.array([0,0,0,0,0,0,1,0])))
        >>> [2]
    TODO: možná to omezit jen na 8 bitů 
    """
    if (len(b) % 8 != 0):
        raise ValueError("The input needs to be divisible by 8")

    if not np.isin(b, [0, 1]).all():
        raise ValueError("Array must contain only 0 and 1.")
        
    n = len(b)//8
    t = b.reshape((n,8))
    byt = np.zeros(n, dtype="uint8")
    for i in range(n):
        v = (t[i] * np.array([128,64,32,16,8,4,2,1])).sum()
        byt[i] = v
    return byt

def message_length(bits):
    """Convert bits to uint32 message length"""

    b = make_byte(np.array(bits))
    n = 256**3*b[0] + 256**2*b[1] + 256*b[2] + b[3]
    return n

def decode(key, sfile, dfile):
    """Extract a hidden message"""
    
    #  Load the file with the hidden message as bits
    src = make_bit(np.fromfile(sfile, dtype="uint8"))

    #  The first four bytes are the message length
    rng = Reng(mode="int", low=1, high=16, seed=key)
    step = rng.random(32)
    bits = []
    idx = [step[0]]
    for i in range(1, len(step)):
        idx.append(idx[-1]+step[i])
    for i in range(len(idx)):
        bits.append(src[idx[i]])
    n = message_length(bits)

    #  Read that many bits continuing from last position
    offset = idx[-1]
    step = rng.random(8*n)
    idx = [offset + step[0]]
    bits = []
    for i in range(1, len(step)):
        idx.append(idx[-1]+step[i])
    for i in range(len(idx)):
        bits.append(src[idx[i]])
    dest = make_byte(np.array(bits))
    dest.tofile(dfile)

def encode(key: int, source_file: str, dump_file: str, pool_file: str) -> None:
    """Hide a message
    
    Insert source_file into pool_file (good random file).

    Output is a dump_file (pool_file with inserted source_file), source_file bits
        are spread across pool_file based on random generator. (key used for seed)
    """
    
    #  Read binary file byte by byte
    src = np.fromfile(source_file, dtype="uint8")

    # len of the source_file array in hex (8 digit zero padded hex: 0000ffff)
    s = format(len(src), "08x")

    # parse "s", insert b0-b3 [0-255] as a start of src file
    # and translate bytes [0-255] to binary format [0 0 0 0 0 0 0 0]
    # firt 4 bytes info about source file length
    b3 = int(s[0:2],16);  b2 = int(s[2:4],16)
    b1 = int(s[4:6],16);  b0 = int(s[6:8],16)
    src = make_bit(np.hstack(([b3,b2,b1,b0],src)))


    #  Get random steps based on supplied key
    step = Reng(mode="int", low=1, high=16, seed=key).random(len(src))
    idx = [step[0]]
    for i in range(1, len(step)):
        idx.append(idx[-1]+step[i])
    
    # upload pool file (random binary file) and check size
    pool = make_bit(np.fromfile(pool_file, dtype="uint8"))
    if (len(pool) <= idx[-1]):
        print("Pool file is too small")
        exit(1)

    #  Alter bits by steps to match source file
    for i in range(len(src)):
        pool[idx[i]] = src[i]

    #  Convert back to bytes and dump the output file
    dest = make_byte(pool)
    dest.tofile(dump_file)

if __name__ == "__main__":
    main()