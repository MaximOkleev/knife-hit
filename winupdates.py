"""Native Windows HTTPS fallback when the packaged OpenSSL context is unavailable."""
from ctypes import WinDLL, byref, create_string_buffer, create_unicode_buffer, sizeof
from ctypes.wintypes import DWORD, HANDLE, LPCWSTR, LPVOID, BOOL
from ctypes import c_size_t

dll=WinDLL('wininet',use_last_error=True)

def bind(name,ret,*args):
    fn=getattr(dll,name)
    fn.restype=ret
    fn.argtypes=args
    return fn

open_session=bind('InternetOpenW',HANDLE,LPCWSTR,DWORD,LPCWSTR,LPCWSTR,DWORD)
open_url=bind('InternetOpenUrlW',HANDLE,HANDLE,LPCWSTR,LPCWSTR,DWORD,DWORD,c_size_t)
close=bind('InternetCloseHandle',BOOL,HANDLE)
option=bind('InternetQueryOptionW',BOOL,HANDLE,DWORD,LPVOID,LPVOID)
set_option=bind('InternetSetOptionW',BOOL,HANDLE,DWORD,LPVOID,DWORD)
status=bind('HttpQueryInfoW',BOOL,HANDLE,DWORD,LPVOID,LPVOID,LPVOID)
read=bind('InternetReadFile',BOOL,HANDLE,LPVOID,DWORD,LPVOID)

def fetch(url,agent,redirect):
    session=open_session(agent,0,None,None,0)
    if not session: raise OSError('WinINet session')
    try:
        timeout=DWORD(14000)
        for setting in (2,5,6):
            set_option(session,setting,byref(timeout),sizeof(timeout))
        # Reload, no disk cache, no cookies and no interactive prompts.
        req=open_url(session,url,None,0,0x80000000|0x04000000|0x00080000|0x00000200,0)
        if not req: raise OSError('WinINet request')
        try:
            code=DWORD()
            size=DWORD(sizeof(code))
            if not status(req,19|0x20000000,byref(code),byref(size),None) or code.value!=200:
                raise OSError('HTTP '+str(code.value))
            if redirect:
                buf=create_unicode_buffer(4096)
                size=DWORD(sizeof(buf))
                if not option(req,34,buf,byref(size)): raise OSError('Redirect')
                return buf.value
            out=bytearray()
            part=create_string_buffer(16384)
            n=DWORD()
            while len(out)<256000:
                if not read(req,part,sizeof(part),byref(n)): raise OSError('Read')
                if not n.value: break
                out.extend(part.raw[:n.value])
            return bytes(out)
        finally:close(req)
    finally:close(session)
