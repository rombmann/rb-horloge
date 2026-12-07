import struct
def lzw(indices, mcs=8):
    clear=1<<mcs; eoi=clear+1
    out=bytearray(); bitbuf=0; nbits=0
    def emit(code,size):
        nonlocal bitbuf,nbits
        bitbuf|=code<<nbits; nbits+=size
        while nbits>=8:
            out.append(bitbuf&255); bitbuf>>=8; nbits-=8
    size=mcs+1; nxt=eoi+1; table={}
    emit(clear,size)
    it=iter(indices)
    try: prefix=next(it)
    except StopIteration:
        emit(eoi,size); 
        if nbits: out.append(bitbuf&255)
        return bytes(out)
    for c in it:
        k=(prefix,c); v=table.get(k)
        if v is not None: prefix=v; continue
        emit(prefix,size)
        if nxt<4096:
            table[k]=nxt; nxt+=1
            if nxt>(1<<size) and size<12: size+=1
        else:
            emit(clear,size); table={}; size=mcs+1; nxt=eoi+1
        prefix=c
    emit(prefix,size); emit(eoi,size)
    if nbits: out.append(bitbuf&255)
    return bytes(out)
def subblocks(data):
    o=bytearray()
    for i in range(0,len(data),255):
        ch=data[i:i+255]; o.append(len(ch)); o+=ch
    o.append(0); return bytes(o)
def gce(delay_cs,disposal,transp=None):
    packed=(disposal<<2)|(1 if transp is not None else 0)
    return b'\x21\xF9\x04'+bytes([packed])+struct.pack('<H',delay_cs)+bytes([transp or 0])+b'\x00'
def frame(indices,w,h,left=0,top=0,delay=0,disposal=1,transp=None):
    return gce(delay,disposal,transp)+b'\x2C'+struct.pack('<HHHH',left,top,w,h)+b'\x00'+b'\x08'+subblocks(lzw(indices))
def header(w,h,palette768):
    assert len(palette768)==768
    return b'GIF89a'+struct.pack('<HH',w,h)+bytes([0xF7,0,0])+bytes(palette768)
NETSCAPE=b'\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00'
def header_loop(w,h,palette768): return header(w,h,palette768)+NETSCAPE
def noop(transp=255,delay=0):
    return gce(delay,1,transp)+b'\x2C'+struct.pack('<HHHH',0,0,1,1)+b'\x00'+b'\x08'+subblocks(lzw([transp]))
