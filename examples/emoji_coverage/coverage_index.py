"""Read the Unicode index of a Pebble bitmap font, without rendering or extracting art."""
from pathlib import Path
from struct import Struct, unpack_from
from hashlib import sha1, sha256
import sys,json

def entries(data):
    if len(data) < 10:
        raise ValueError("incomplete PBF header")
    version, height, count, fallback, buckets, cpwidth = unpack_from('<BBHHBB', data)
    if version not in (2,3) or cpwidth not in (2,4) or not buckets:
        raise ValueError("unsupported font format")
    head, flags = (8,0) if version == 2 else (data[8],data[9])
    if version == 3 and head != 10:
        raise ValueError("unknown header size")
    entry = Struct('<'+('H' if cpwidth==2 else 'I')+('H' if flags & 1 else 'I'))
    start = head+4*buckets
    end = start+count*entry.size
    if end>len(data):
        raise ValueError("truncated table")
    codes=set()
    indices=set()
    for bucket in range(buckets):
        key, length, addr = unpack_from('<BBH',data,head+bucket*4)
        if addr%entry.size or addr+length*entry.size>count*entry.size:
            raise ValueError("bad span")
        for i in range(length):
            pos = start+addr+i*entry.size
            cp, off = entry.unpack_from(data,pos)
            if cp>0x10ffff or 0xd800<=cp<=0xdfff or cp in codes or pos in indices or end+off>=len(data):
                raise ValueError("invalid or duplicate entry")
            codes.add(cp)
            indices.add(pos)
    if len(codes)!=count:
        raise ValueError("wrong count")
    # Check the hash lookup against a separate linear pass over the index.
    linear={v[0] for v in entry.iter_unpack(data[start:end])}
    if linear!=codes:
        raise ValueError("index mismatch")
    return dict(height=height,version=version,header_count=count,fallback=fallback,
                fallback_in_index=fallback in codes,codes=sorted(codes))

def inspect(data,expected=None):
    git=sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()
    if expected and git!=expected:
        raise ValueError('source does not match pinned blob')
    return dict(size=len(data),sha=git,sha256=sha256(data).hexdigest(),**entries(data))

if __name__=='__main__':
    print(json.dumps(inspect(Path(sys.argv[1]).read_bytes()),indent=2))
